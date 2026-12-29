package com.onlyterp.terppilot.ui

import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as words
import androidx.lifecycle.compose.LifecycleResumeEffect
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import java.net.InetAddress
import terp.core.brains.AddressBrain

// Only use a numeric private address and the advertised port. Ignore TXT, paths and display names.
internal fun suggestedServer(ip: InetAddress?, port: Int): String? {
    if (ip == null || port !in 1..65535) return null
    val bytes = ip.address
    val local = if (bytes.size == 4) ip.isSiteLocalAddress else (bytes[0].toInt() and 0xfe) == 0xfc
    if (!local) return null
    val host = ip.hostAddress ?: return null
    val url = "http://" + (if (bytes.size == 4) host else "[$host]") + ":$port/v1"
    return url.takeIf { AddressBrain.wrong(it) == null }
}

internal val modelServices = listOf("_ollama._tcp", "_lmstudio._tcp", "_llamacpp._tcp", "_openai._tcp", "_terppilot._tcp")

// API 30 through 33 support just one resolve at a time. Serialize callbacks on the main thread.
@Suppress("DEPRECATION")
private class Nearby(private val nsd: NsdManager, private val show: (List<String>) -> Unit) {
    private val main = Handler(Looper.getMainLooper())
    private val listeners = mutableListOf<NsdManager.DiscoveryListener>()
    private val known = mutableMapOf<Pair<String, String>, NsdServiceInfo>()
    private val found = mutableMapOf<Pair<String, String>, String>()
    private val queue = ArrayDeque<Pair<Pair<String, String>, NsdServiceInfo>>()
    private var resolving = false
    private var stopped = false

    private fun publish() = show(found.values.distinct().sorted().take(8))

    private fun resolveNext() {
        if (stopped || resolving) return
        while (queue.isNotEmpty()) {
            val (key, info) = queue.removeFirst()
            if (known[key] !== info) continue
            resolving = true
            val callback = object : NsdManager.ResolveListener {
                override fun onResolveFailed(serviceInfo: NsdServiceInfo, errorCode: Int) = finish(null)
                override fun onServiceResolved(serviceInfo: NsdServiceInfo) = finish(serviceInfo)
                private fun finish(service: NsdServiceInfo?) {
                    main.post {
                        if (stopped) return@post
                        if (known[key] === info && service != null) {
                            suggestedServer(service.host, service.port)?.let { found[key] = it; publish() }
                        }
                        resolving = false
                        resolveNext()
                    }
                }
            }
            try { nsd.resolveService(info, callback); return }
            catch (_: RuntimeException) { resolving = false }
        }
    }

    fun start() {
        for (type in modelServices) {
            val listener = object : NsdManager.DiscoveryListener {
                override fun onServiceFound(info: NsdServiceInfo) {
                    main.post {
                        val key = type to info.serviceName
                        if (stopped || key in known || known.size >= 32 || queue.size >= 32) return@post
                        known[key] = info
                        queue.addLast(key to info)
                        resolveNext()
                    }
                }
                override fun onServiceLost(info: NsdServiceInfo) {
                    main.post {
                        if (stopped) return@post
                        val key = type to info.serviceName
                        known.remove(key)
                        if (found.remove(key) != null) publish()
                    }
                }
                override fun onDiscoveryStarted(serviceType: String) {}
                override fun onDiscoveryStopped(serviceType: String) {}
                override fun onStartDiscoveryFailed(serviceType: String, errorCode: Int) {}
                override fun onStopDiscoveryFailed(serviceType: String, errorCode: Int) {}
            }
            try {
                nsd.discoverServices(type, NsdManager.PROTOCOL_DNS_SD, listener)
                listeners.add(listener)
            } catch (_: RuntimeException) { /* Manual entry still works if local access is unavailable. */ }
        }
    }

    fun stop() {
        stopped = true
        for (listener in listeners) try { nsd.stopServiceDiscovery(listener) } catch (_: RuntimeException) {}
        listeners.clear()
    }
}

@Composable internal fun NearbyServers(enabled: Boolean, fill: (String) -> Unit) {
    val context = LocalContext.current
    var addresses by remember { mutableStateOf(emptyList<String>()) }
    var running by remember { mutableStateOf(true) }
    var retry by remember { mutableIntStateOf(0) }
    LifecycleResumeEffect(retry) {
        addresses = emptyList()
        running = true
        val scan = context.getSystemService(NsdManager::class.java)?.let { Nearby(it) { list -> addresses = list } }
        val main = Handler(Looper.getMainLooper())
        val end = Runnable { scan?.stop(); running = false }
        scan?.start()
        main.postDelayed(end, 12000L)
        onPauseOrDispose { main.removeCallbacks(end); scan?.stop() }
    }
    Group(words(S.nearby_servers))
    for (url in addresses) Press(url, Kind.PLAIN, enabled = enabled) { fill(url) }
    if (running) Body(words(S.brain_reading))
    else {
        if (addresses.isEmpty()) Body(words(S.nearby_none))
        Press(words(S.brain_again), Kind.PLAIN, enabled = enabled) { retry++ }
    }
}
