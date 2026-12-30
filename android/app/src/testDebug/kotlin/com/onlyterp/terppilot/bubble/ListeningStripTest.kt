package com.onlyterp.terppilot.bubble

import org.junit.Assert.*
import org.junit.Test
import terp.core.View

class ListeningStripTest {
    private val listening = View(mode = View.Mode.LISTENING)

    @Test fun aLongTranscriptAndFollowUpsKeepTheSameControls() {
        for (state in listOf(listening, listening.copy(heard = "long ".repeat(90)), listening.copy(following = true))) {
            assertTrue(state.listeningStrip(384f, 680f, 1f))
            assertTrue(state.listeningStrip(380f, 185f, 1.3f))
        }
    }

    @Test fun preserveWakeNoticeAndLargeTextAndNeverHideTheReviewButton() {
        assertFalse(listening.copy(wake = View.Wake.ARMED).listeningStrip(384f, 700f, 1f))
        assertFalse(listening.listeningStrip(384f, 700f, 2f))
        assertFalse(listening.listeningStrip(220f, 700f, 1f))
        assertFalse(listening.listeningStrip(380f, 100f, 1f))
        for (mode in View.Mode.values().filterNot { it == View.Mode.LISTENING })
            assertFalse(listening.copy(mode = mode).listeningStrip(384f, 700f, 1f))
    }
}
