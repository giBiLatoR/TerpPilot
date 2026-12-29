package com.onlyterp.terppilot.services

import org.junit.Assert.*
import org.junit.Test
import terp.core.Kind
import terp.core.Row

class SpotifyPlaybackTest {
    private val query = "Example radio"
    private val pause = Row(6, Kind.BUTTON, "Pause")
    private val search = listOf(
        Row(1, Kind.FIELD, "Search", value = query),
        Row(2, Kind.ROW, "Example Radio, Playlist", selected = true),
        Row(3, Kind.ROW, "Example, Song, Playing"),
        Row(4, Kind.ROW, "Example Radio, Playlist"),
        Row(5, Kind.ROW, "Example Radio Live, Playlist")
    )

    @Test fun theExactPlayingPlaylistCanShareItsNameWithAnotherResult() {
        val current = search.toMutableList()
        current[1] = current[1].copy(label = "Example Radio, Playlist, Playing")
        assertEquals(MusicMatch.PLAYING, spotifyMatch(query, current, true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, current, false))
    }

    @Test fun aGreenSavedCheckAnActiveSongAndAGenericPauseAreNotProof() {
        assertEquals(MusicMatch.DUPLICATE, spotifyMatch(query, search + pause, true))
        assertEquals(MusicMatch.UNKNOWN, spotifyMatch(query, listOf(search.first(), search.last(), pause), true))
        assertEquals(MusicMatch.FOUND, spotifyMatch(query, listOf(search[1], pause), true))
    }

    @Test fun sourceMustMatchAndPlaybackMustBeActive() {
        val source = Row(7, Kind.TEXT, "Playing from playlist, Example Radio")
        assertEquals(MusicMatch.PLAYING, spotifyMatch(query, search + source + pause, true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, search + source, true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, search + source + pause, false))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, search + source.copy(label = "Playing from playlist Other") + pause, true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, search + source + pause + source, true))
    }

    @Test fun rejectWebPrivateDisabledAndConflictingLabels() {
        val named = pause.copy(label = "Pause playlist Example Radio")
        assertEquals(MusicMatch.PLAYING, spotifyMatch(query, listOf(named), true))
        for (row in listOf(named.copy(web = true), named.copy(secret = true), named.copy(enabled = false),
            named.copy(label = "Pause playlist Example Radio Plus"), named.copy(kind = Kind.FIELD)))
            assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, listOf(row), true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, listOf(named, Row(7, Kind.TEXT, "Paused")), true))
    }

    @Test fun spotifyPlayerButtonsAreSeparateFromPlaylistButtons() {
        val title = Row(8, Kind.ROW, "Example", code = "track_info_view_title")
        val player = Row(9, Kind.ROW, "Play", code = "play_pause_button")
        val similar = Row(10, Kind.TEXT, "Exampleton Radio")
        val view = listOf(title, player, similar, Row(11, Kind.ROW, "Play playlist"))
        assertEquals(MusicMatch.PAUSED, spotifyMatch(query, view, true))
        assertEquals(MusicMatch.PAUSED, spotifyMatch(query, view + search[1].copy(value = "Playing"), true))
        val playing = player.copy(label = "Pause")
        assertEquals(MusicMatch.UNKNOWN, spotifyMatch(query, listOf(playing, similar, title), true))
        assertEquals(MusicMatch.PLAYING, spotifyMatch("example", listOf(playing, title), true))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch("example", listOf(playing, title), false))
        assertNotEquals(MusicMatch.PLAYING, spotifyMatch("example", listOf(pause, title), true))
    }

    @Test fun aPlayingStateMustBelongToTheRequestedTitle() {
        val target = search[1].copy(label = "Example Radio, Playlist • Spotify • Made for you")
        assertEquals(MusicMatch.PLAYING, spotifyMatch(query, search + target.copy(value = "Currently playing"), true))
        for (state in listOf("Added", "Checked", "Selected", "Saved", "Playing sample"))
            assertNotEquals(MusicMatch.PLAYING, spotifyMatch(query, search + target.copy(value = state), true))
        assertEquals(MusicMatch.PLAYING, spotifyMatch(query, search + pause +
            Row(10, Kind.TEXT, "Playing from playlist: Example Radio"), true))
    }
}
