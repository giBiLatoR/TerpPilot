package com.onlyterp.terppilot.ui

import org.junit.Assert.*
import org.junit.Test
import terp.core.MemoryStore
import terp.core.Settings
import terp.core.Settings.BrainKind.*

class SecondChoiceTest {
    private val local = Settings.All(brain = ADDRESS, address = "http://127.0.0.1:8177/v1", model = "small",
        pictures = true, sees = true)
    private val plan = Settings.Second("gpt-6.2-sol", true)

    @Test fun pairingRequiresAnExplicitChoiceAndStaysOnThisPrimary() {
        val settings = Settings(MemoryStore())
        settings.all = local
        assertNull(settings.all.paired())
        assertSame(local, local.brainFor(true))
        val paired = local.copy(second = plan)
        settings.all = paired
        assertEquals(paired, settings.all)
        assertSame(paired, paired.brainFor(false))
        val other = paired.brainFor(true)
        assertEquals(CHATGPT, other.brain)
        assertEquals("medium", other.planEffort)
        assertFalse(other.pictures || other.sees || other.planFast)
        assertEquals("", other.address)
        settings.all = paired.copy(address = "http://192.168.1.5:8080/v1")
        assertNull(settings.all.second)
        assertNull(paired.copy(brain = NONE).paired())
        assertNull(paired.copy(address = "https://example.com/v1").paired())
        assertNull(paired.usePlan("gpt-6.2-sol").second)
    }

    @Test fun secondModelOnSameServerUsesNoPlanAndNoPictures() {
        val paired = local.copy(second = Settings.Second("large", false))
        val other = paired.brainFor(true)
        assertEquals(ADDRESS, other.brain)
        assertEquals(local.address, other.address)
        assertEquals("large", other.model)
        assertFalse(other.pictures || other.sees)
        assertNull(local.copy(second = Settings.Second("small", false)).paired())
    }

    @Test fun privacyPageNamesBothRecipientsOnlyWhenEnabled() {
        fun services(choice: Settings.All) = privacyLines(choice, true, false, 34).recipients.map { it.destination }
        assertEquals(1, services(local).size)
        val both = services(local.copy(second = plan))
        assertEquals(2, both.size)
        assertTrue("api.openai.com" in both)
        assertEquals(1, services(local.copy(second = Settings.Second("large", false))).size)
    }
}
