package com.onlyterp.terppilot.ui

import android.content.Intent
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as words
import androidx.core.net.toUri
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import kotlinx.coroutines.*
import terp.core.Settings
import terp.core.addressKey
import terp.core.brains.AddressBrain

internal fun Settings.All.canPair() = brain == Settings.BrainKind.ADDRESS && model.isNotBlank() &&
    AddressBrain.wrong(address) == null && localAddress(address)

internal fun Settings.All.paired() = second?.takeIf {
    canPair() && it.model.isNotBlank() && (it.chatGpt || it.model != model)
}

/** The second model never receives keys for the primary server or handles action planning. */
internal fun Settings.All.brainFor(thinking: Boolean): Settings.All {
    val other = paired()?.takeIf { thinking } ?: return this
    return if (other.chatGpt) usePlan(other.model).copy(address = "")
    else copy(model = other.model, sees = false, pictures = false, second = null)
}

@Composable internal fun SecondChoice(ui: Pages, lost: Boolean) {
    val choice = ui.settings
    val selected = choice.paired()
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val plan = ui.app.chatGpt
    var loading by remember { mutableStateOf<Job?>(null) }
    var options by remember { mutableStateOf(emptyList<Settings.Second>()) }
    var issue by remember { mutableIntStateOf(0) }
    var cloud by remember { mutableStateOf(false) }
    val ready = !ui.writing && loading == null
    fun choose(second: Settings.Second?) {
        if (!ready) return
        options = emptyList()
        issue = 0
        ui.change { if (it == choice) it.copy(second = second) else it }
    }
    fun catalog(chatGpt: Boolean) {
        if (!ready) return
        issue = 0
        options = emptyList()
        cloud = chatGpt
        loading = scope.launch {
            try {
                val names = withContext(Dispatchers.IO) {
                    if (chatGpt) {
                        if (!plan.status().connected) plan.signIn { link ->
                            withContext(Dispatchers.Main) {
                                context.startActivity(Intent(Intent.ACTION_VIEW, link.toUri()).addCategory(Intent.CATEGORY_BROWSABLE))
                            }
                        }
                        val all = plan.models()
                        (listOf(recommended(all)) + all).map { it.id }.distinct()
                    } else {
                        AddressBrain.models(choice.address, ui.app.keys.get(choice.addressKey())).filter { it != choice.model }
                    }
                }
                if (names.isEmpty()) issue = S.second_missing
                else options = names.map { Settings.Second(it, chatGpt) }
            } catch (_: TimeoutCancellationException) { issue = S.plan_failed }
            catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { issue = if (chatGpt) S.plan_failed else S.brain_local_error }
            finally {
                loading = null
                ui.refresh++
            }
        }
    }
    Card(Modifier.fillMaxWidth().found(ui, "thinking.second")) {
        Group(words(S.second_title))
        Body(words(S.second_local_info))
        if (selected != null) {
            Body(words(if (selected.chatGpt) S.plan_name else S.brain_server) + " · " + selected.model)
            Press(words(S.second_off), Kind.PLAIN, enabled = ready) { choose(null) }
        }
        Press(words(S.second_server), enabled = ready) { catalog(false) }
        Body(words(S.second_cloud_info))
        Press(words(S.second_cloud), enabled = ready && !lost) { catalog(true) }
        if (loading != null) {
            Body(words(S.plan_choose))
            Press(words(S.cancel), Kind.PLAIN) { loading?.cancel() }
        }
        if (issue != 0) Body(words(issue))
        if (options.isNotEmpty()) {
            Group(words(if (cloud) S.plan_name else S.brain_server))
            for (option in options) {
                ChoiceCard(option.model, words(if (cloud) S.second_cloud else S.second_server), selected == option) {
                    choose(option)
                }
            }
            Press(words(S.cancel), Kind.PLAIN) { options = emptyList() }
        }
    }
}
