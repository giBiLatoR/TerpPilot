package com.onlyterp.terppilot.ui

import java.net.InetAddress
import org.junit.Assert.*
import org.junit.Test

class NearbyTest {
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
