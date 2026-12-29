package com.onlyterp.terppilot.services

import com.onlyterp.terppilot.hands.Device
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withTimeoutOrNull
import terp.core.Closed
import terp.core.Kind
import terp.core.Line
import terp.core.Row
import terp.core.Trouble
import terp.core.Unsure
import terp.core.containsSecret

internal enum class MusicMatch { PLAYING, DUPLICATE, FOUND, PAUSED, UNKNOWN }

private val spaces = Regex("\\s+")
private fun String.normalized() = trim().lowercase().replace(spaces, " ")

/** A selected result can just be saved to the library. Require playback words on the exact title. */
internal fun spotifyMatch(query: String, rows: List<Row>, active: Boolean): MusicMatch {
    val wanted = query.normalized()
    if (wanted.isBlank() || wanted.length > 120 || containsSecret(query) || rows.any { it.secret || it.web })
        return MusicMatch.UNKNOWN
    val items = rows.filter { it.enabled && it.url.isBlank() && it.kind in setOf(Kind.TEXT, Kind.BUTTON, Kind.ROW) }
    val labels = items.map { it.label.normalized() }
    val names = setOf(wanted, "$wanted, playlist", "playlist, $wanted",
        "$wanted, playlist, spotify, made for you", "$wanted, playlist • spotify • made for you")
    val exact = labels.count { it in names }
    val matches = when {
        exact > 1 -> MusicMatch.DUPLICATE
        exact == 1 -> MusicMatch.FOUND
        else -> MusicMatch.UNKNOWN
    }
    // Spotify exposes its player separately from search results. A Play button there means
    // that another app's audio must not make this request look successful.
    val controls = items.filter { it.code == "play_pause_button" }
    val control = controls.singleOrNull()?.label?.normalized()
    if (control == "play") return MusicMatch.PAUSED
    if (!active || labels.any { it == "paused" || it.startsWith("paused, ") } ||
        controls.isNotEmpty() && control != "pause") return matches
    val title = items.singleOrNull { it.code == "track_info_view_title" }?.label?.normalized()
    if (title == wanted && control == "pause") return MusicMatch.PLAYING
    val sources = labels.filter { it.startsWith("playing from ") }
    val sourceMatches = sources.singleOrNull() in setOf("playing from playlist $wanted", "playing from playlist, $wanted",
        "playing from playlist: $wanted")
    if (sources.isNotEmpty() && !sourceMatches) return matches
    val pause = items.count { (it.kind == Kind.BUTTON || it.code == "play_pause_button") && it.label.normalized() == "pause" }
    val named = items.count {
        val text = it.label.normalized()
        it.kind == Kind.BUTTON && text in setOf("pause playlist $wanted", "pause $wanted", "pause, $wanted") ||
            text in names && it.value.normalized() in setOf("playing", "now playing", "currently playing") ||
            names.any { name -> text == "$name, playing" || text == "playing, $name" || text == "$name, now playing" ||
                text == "now playing, $name" || text == "currently playing, $name" || text == "$name, currently playing" }
    }
    // A track can be playing inside a playlist with a different name.
    if (named == 1 || sourceMatches && pause == 1) return MusicMatch.PLAYING
    return matches
}

internal suspend fun checkSpotify(query: String, closed: Closed, active: () -> Boolean): Line {
    val device = Device(closed) { false }
    val answer = withTimeoutOrNull(1500L) {
        var last = MusicMatch.UNKNOWN
        var previousKey: Int? = null
        repeat(5) { attempt ->
            if (attempt > 0) delay(150)
            currentCoroutineContext().ensureActive()
            val page = device.current() ?: return@withTimeoutOrNull MusicMatch.UNKNOWN
            if (page.pack != "com.spotify.music" || page.closed != null || page.isBrowser || page.url.isNotBlank())
                return@withTimeoutOrNull MusicMatch.UNKNOWN
            try {
                page.readAll()
            } catch (_: Trouble) {
                previousKey = null
                last = MusicMatch.UNKNOWN
                return@repeat
            }
            if (device.locked || page.closed != null || page.dialog != null || page.partial)
                return@withTimeoutOrNull MusicMatch.UNKNOWN
            val match = spotifyMatch(query, page.rows, active())
            if (match == MusicMatch.PLAYING && last == match && previousKey == page.key &&
                device.current()?.let { it.pack == page.pack && it.key == page.key && it.closed == null } == true)
                return@withTimeoutOrNull match
            previousKey = page.key
            last = match
        }
        if (last == MusicMatch.PLAYING) MusicMatch.UNKNOWN else last
    }
    currentCoroutineContext().ensureActive()
    if (device.locked) throw Unsure(Line(PhoneText.LOCKED_WAIT))
    return when (answer) {
        MusicMatch.PLAYING -> Line(PhoneText.PLAYING)
        MusicMatch.PAUSED -> throw Unsure(Line(PhoneText.SPOTIFY_PAUSED))
        MusicMatch.DUPLICATE -> throw Unsure(Line(PhoneText.SPOTIFY_DUPLICATE))
        MusicMatch.FOUND -> throw Unsure(Line(PhoneText.SPOTIFY_FOUND))
        else -> throw Unsure(Line(PhoneText.MUSIC_UNSURE))
    }
}
