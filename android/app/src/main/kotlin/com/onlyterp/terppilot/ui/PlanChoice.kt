package com.onlyterp.terppilot.ui

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.AlertDialog
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as words
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import kotlinx.coroutines.*
import terp.core.Settings
import terp.core.Settings.BrainKind
import terp.core.brains.ChatGptPlan

internal fun Settings.All.usePlan(id: String) = copy(brain = BrainKind.CHATGPT, model = id, sees = false, pictures = false)

@Composable internal fun PlanChoice(ui: Pages, lost: Boolean) {
    val plan = ui.app.chatGpt
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val active = ui.settings.brain == BrainKind.CHATGPT
    val status by produceState<ChatGptPlan.Status?>(null, ui.refresh) {
        value = withContext(Dispatchers.IO) { plan.status() }
    }
    var work by remember { mutableStateOf<Job?>(null) }
    var signing by remember { mutableStateOf(false) }
    var available by remember { mutableStateOf(emptyList<ChatGptPlan.Model>()) }
    var message by remember { mutableIntStateOf(0) }
    var expanded by remember { mutableStateOf(active) }
    val ready = work == null && !ui.writing && !lost && status != null

    fun browse(url: String) {
        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply {
            addCategory(Intent.CATEGORY_BROWSABLE)
        })
    }
    fun load(login: Boolean, another: Boolean = false) {
        if (!ready) return
        signing = login
        available = emptyList()
        message = 0
        work = scope.launch {
            try {
                if (login) {
                    plan.signIn(another) { link -> withContext(Dispatchers.Main) { browse(link) } }
                    signing = false
                    ui.refresh++
                }
                available = plan.models()
            } catch (_: TimeoutCancellationException) { message = S.plan_failed }
            catch (e: CancellationException) { throw e }
            catch (_: Exception) { message = S.plan_failed }
            finally {
                signing = false
                work = null
                ui.refresh++
            }
        }
    }
    fun signOut() {
        if (!ready) return
        var revoked = false
        ui.edit(after = {
            available = emptyList()
            message = if (revoked) 0 else S.plan_local_only
        }) {
            val old = ui.app.settings.all
            if (old.brain == BrainKind.CHATGPT) {
                ui.app.settings.all = old.copy(brain = BrainKind.NONE, model = "", sees = false, pictures = false)
                ui.app.lastAnswer.value = null
            }
            revoked = runBlocking { plan.signOut() }
        }
    }
    if (status?.welcome == true) {
        fun dismiss() { scope.launch { plan.welcomed(); ui.refresh++ } }
        AlertDialog(onDismissRequest = { dismiss() }, title = { Group(words(S.plan_name)) },
            text = { Body(words(S.plan_welcome)) }, confirmButton = { Press(words(S.done)) { dismiss() } })
    }
    Card(Modifier.fillMaxWidth().found(ui, "thinking.chatgpt"), chosen = active) {
        Group(words(if (active && status?.connected == true) S.plan_active else S.plan_name))
        Body(words(S.plan_more))
        if (message != 0) Body(words(message))
        when {
            work != null -> {
                Body(words(if (signing) S.plan_wait else S.plan_choose))
                Press(words(S.cancel), Kind.PLAIN) { work?.cancel() }
            }
            status?.connected != true -> {
                Press(words(S.plan_continue), Kind.MAIN, enabled = ready) { expanded = true; load(true) }
                if (status?.registered == true) Press(words(S.plan_another), Kind.PLAIN, enabled = ready) {
                    expanded = true
                    load(true, another = true)
                }
            }
            else -> {
                if (available.isNotEmpty() && expanded) {
                    Group(words(S.plan_choose))
                    for (model in available) {
                        val selected = active && ui.settings.model == model.id
                        ChoiceCard(model.title, model.id, selected) {
                            if (ready && !selected) {
                                ui.change {
                                    ui.app.lastAnswer.value = null
                                    it.usePlan(model.id)
                                }
                                expanded = false
                            }
                        }
                    }
                }
                Press(words(if (expanded && (message != 0 || available.isNotEmpty())) S.plan_retry else S.plan_choose),
                    enabled = ready) { expanded = true; load(false) }
                if (message != 0) Press(words(S.plan_continue), enabled = ready) { load(true) }
                Press(words(S.plan_sign_out), Kind.PLAIN, enabled = ready) { signOut() }
            }
        }
        if (status?.connected == true || message == S.plan_local_only) Press(words(S.plan_manage), Kind.PLAIN) {
            try { browse("https://chatgpt.com/settings/usage") } catch (_: Exception) { message = S.plan_failed }
        }
    }
}
