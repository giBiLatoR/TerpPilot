package com.onlyterp.terppilot.ui

import androidx.compose.runtime.*
import androidx.compose.ui.res.stringResource as words
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import kotlinx.coroutines.*
import terp.core.Settings
import terp.core.Settings.BrainKind
import terp.core.addressKey
import terp.core.brains.AddressBrain

internal const val DESKTOP_ADDRESS = "http://127.0.0.1:8177/v1"
internal const val DESKTOP_MODEL = "inkling2-orca-dflash2"

internal fun Settings.All.onDesktop(catalog: List<String>): Settings.All? =
    if (DESKTOP_MODEL in catalog) candidate(false, DESKTOP_ADDRESS, DESKTOP_MODEL, false) else null

/** This preset is separate from LAN discovery. The user first connects this loopback port to their PC. */
@Composable internal fun DesktopChoice(ui: Pages) {
    val selected = ui.settings.let { it.brain == BrainKind.ADDRESS && it.address == DESKTOP_ADDRESS && it.model == DESKTOP_MODEL }
    var checking by remember { mutableStateOf(false) }
    var failed by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Card(chosen = selected) {
        Group("Inkling 2 Mini")
        Body(words(S.quick_local_info))
        if (failed) Body(words(S.quick_unavailable))
        Press(words(if (selected) S.brain_check_again else S.quick_local), enabled = !checking && !ui.writing, busy = checking) {
            checking = true
            failed = false
            scope.launch {
                try {
                    val models = AddressBrain.models(DESKTOP_ADDRESS)
                    val next = ui.settings.onDesktop(models)
                    if (next == null || withContext(Dispatchers.IO) { !ui.app.keys.get(next.addressKey()).isNullOrBlank() }) {
                        failed = true
                    } else if (!selected) {
                        ui.change { before ->
                            ui.app.lastAnswer.value = null
                            before.onDesktop(models) ?: before
                        }
                    } else ui.show(DESKTOP_MODEL)
                } catch (e: CancellationException) { throw e }
                catch (_: Exception) { failed = true }
                finally { checking = false }
            }
        }
    }
}
