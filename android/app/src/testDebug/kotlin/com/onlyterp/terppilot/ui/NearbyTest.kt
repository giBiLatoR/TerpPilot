package com.onlyterp.terppilot.ui

import java.net.InetAddress
import org.junit.Assert.*
import org.junit.Test

class NearbyTest {
    @Test fun desktopIsCheckedWithoutAnAdvertisementOrKey() = kotlinx.coroutines.runBlocking {
        assertTrue(connectedDesktop { url ->
            assertEquals("http://127.0.0.1:8177/v1", url)
            listOf("inkling2-orca-dflash2")
        })
        assertFalse(connectedDesktop { listOf("other") })
        assertFalse(connectedDesktop { throw java.io.IOException() })
        try {
            connectedDesktop { throw kotlinx.coroutines.CancellationException() }
            fail("Cancellation must leave the screen")
        } catch (_: kotlinx.coroutines.CancellationException) {}
    }

    @Test fun onlyModelServicesBecomeSuggestions() {
        val ip = InetAddress.getByName("192.168.1.23")
        fun suggest(type: String, name: String = "", vararg txt: Pair<String, String>) =
            suggestedServer(ip, 8555, type, name, txt.toMap())
        assertNull(suggest("_http._tcp", "Inkjet printer"))
        assertNull(suggest("_https._tcp", "Weather", "path" to "/v1"))
        assertNull(suggest("_printer._tcp", "LM Studio"))
        assertEquals("http://192.168.1.23:8555/v1", suggest("_http._tcp.", "LM Studio (Desktop)"))
        assertEquals("https://192.168.1.23:8555/ml/v1", suggest("_https._tcp", "Desktop", "API" to "OpenAI",
            "path" to "/ml/v1/models"))
        assertEquals("http://192.168.1.23:8555/api", suggest("_openwebui._tcp"))
        assertEquals("https://192.168.1.23:8555/v1", suggest("_llama-cpp._tcp", "PC", "tls" to "true"))
        for (path in listOf("//example.org/v1", "/../../v1", "/secret?token=x", "https://user@other/v1"))
            assertEquals("http://192.168.1.23:8555/v1", suggest("_ollama._tcp", "PC", "path" to path))
        assertEquals(serviceGroups.flatten().size, serviceGroups.flatten().distinct().size)
    }

    @Test fun localPresetsDoNotOverridePortsOrChangeFullAddresses() {
        assertTrue("http://192.168.20.2:11434/v1" in hostPresets("192.168.20.2").map { it.second })
        assertTrue("http://desktop.local:1234/v1" in hostPresets("http://desktop.local/").map { it.second })
        assertTrue("http://[fd01::3]:3000/api" in hostPresets("[fd01::3]").map { it.second })
        for (invalid in listOf("", "https://pc.local", "http://pc.local:1234/v1", "pc.local:8080", "public.example",
            "user@pc.local", "127.1", "pc.local?a=b", "10.0.0.2/api", "192.168.0.1:"))
            assertTrue(invalid, hostPresets(invalid).isEmpty())
    }

    @Test fun suggestionsUsePrivateAddressesAndAdvertisedPorts() {
        fun url(ip: String, port: Int) = suggestedServer(InetAddress.getByName(ip), port)
        assertEquals("http://192.168.2.7:11434/v1", url("192.168.2.7", 11434))
        assertEquals("http://10.1.2.3:8177/v1", url("10.1.2.3", 8177))
        assertTrue(url("fd01::3", 1234)!!.endsWith("]:1234/v1"))
        assertNull(suggestedServer(null, 11434))
        for (port in listOf(-1, 0, 65536)) assertNull(url("172.16.1.2", port))
        for (invalid in listOf("127.0.0.1", "169.254.1.2", "203.0.113.2", "224.0.0.251", "::1", "fe80::1", "2001:db8::1"))
            assertNull(invalid, url(invalid, 1234))
    }
}
