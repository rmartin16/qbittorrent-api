from unittest.mock import MagicMock

import pytest

from qbittorrentapi import TorrentDictionary, TrackersList

pytestmark = pytest.mark.offline


@pytest.mark.parametrize("trackers", [[], [{"url": "https://example.org/announce"}]])
def test_included_trackers(trackers):
    client = MagicMock()
    torrent = TorrentDictionary({"hash": "abc", "trackers": trackers}, client)
    assert isinstance(torrent.trackers, TrackersList)
    assert [tracker.url for tracker in torrent.trackers] == [t["url"] for t in trackers]
    client.torrents_trackers.assert_not_called()


@pytest.mark.parametrize("method", ["add_trackers", "edit_tracker", "remove_trackers"])
def test_refresh_included_trackers_after_change(method):
    client = MagicMock()
    torrent = TorrentDictionary({"hash": "abc", "trackers": []}, client)
    getattr(torrent, method)()
    assert torrent.trackers is client.torrents_trackers.return_value
    client.torrents_trackers.assert_called_once_with(torrent_hash="abc")


def test_sync_local_discards_old_trackers():
    client = MagicMock()
    client.torrents_info.return_value = [TorrentDictionary({"hash": "abc"}, client)]
    torrent = TorrentDictionary({"hash": "abc", "trackers": []}, client)
    torrent.sync_local()
    assert torrent.trackers is client.torrents_trackers.return_value

def test_sync_local_does_not_add_trackers():
    client = MagicMock()
    data = {"hash": "abc", "trackers": [{"url": "https://example.org/announce"}]}
    client.torrents_info.return_value = [TorrentDictionary(data, client)]
    torrent = TorrentDictionary({"hash": "abc"}, client)
    torrent.sync_local()
    assert torrent.trackers[0].url == "https://example.org/announce"
    client.torrents_add_trackers.assert_not_called()
