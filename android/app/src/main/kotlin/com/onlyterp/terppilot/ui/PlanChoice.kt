package com.onlyterp.terppilot.ui

import android.content.Intent
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.AlertDialog
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource as words
import androidx.core.net.toUri
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import kotlinx.coroutines.*
import terp.core.Down
import terp.core.Line.Key
import terp.core.Settings
import terp.core.Settings.BrainKind
import terp.core.brains.ChatGptPlan

// Never offer an invented model or attach reasoning options to an unfamiliar catalog entry.
private val preferred = listOf("gpt-6.2-sol", "gpt-6.1-terra", "gpt-6.3-astra")

internal fun recommended(models: List<ChatGptPlan.Model>) =
    preferred.firstNotNullOfOrNull { wanted -> models.find { it.id == wanted } } ?: models.first()

internal fun Settings.All.chatGptEffort() = planEffort.ifEmpty { usePlan(model).planEffort }

internal fun Settings.All.usePlan(id: String) = copy(
    brain = BrainKind.CHATGPT, model = id, sees = false, pictures = false, second = null,
    planEffort = when (id) {
        "gpt-6.3-astra" -> "low"
        in preferred -> "medium"
        else -> ""
    },
    planFast = false
)

internal fun Settings.All.afterLogin(models: List<ChatGptPlan.Model>) =
    if (brain == BrainKind.CHATGPT && models.any { it.id == model }) this else usePlan(recommended(models).id)

@Composable private fun PlanControls(ui: Pages) {
    val current = ui.settings
    if (current.model !in preferred) return
    val effort = current.chatGptEffort()
    val low = effort == "low"
    val target = if (low) "medium" else "low"
    val label = words(if (low) S.quick_low else S.quick_medium)
    Line(words(S.quick_effort), label, opens = false) {
        ui.change { it.copy(planEffort = target) }
    }
    BrainSwitch(words(S.quick_fast), current.planFast, text = words(S.quick_cost), enabled = !ui.writing) { fast ->
        ui.change { it.copy(planFast = fast) }
    }
}

/** In setup this replaces the picker. Successful sign-in never sends someone back through it. */
@Composable internal fun PlanChoice(ui: Pages, lost: Boolean, finishSetup: (() -> Unit)? = null) {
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
    var expanded by remember { mutableStateOf(false) }
    var started by remember { mutableStateOf(false) }
    var welcome by remember { mutableStateOf(false) }
    val ready = work == null && !ui.writing && !lost && status != null
    val failed = words(S.plan_failed)
    fun browse(url: String) {
        context.startActivity(Intent(Intent.ACTION_VIEW, url.toUri()).addCategory(Intent.CATEGORY_BROWSABLE))
    }
    fun load(login: Boolean, another: Boolean = false, activate: Boolean = login) {
        if (!ready) return
        signing = login
        available = emptyList()
        message = 0
        work = scope.launch {
            try {
                if (login) {
                    plan.signIn(another) { link -> withContext(Dispatchers.Main) { browse(link) } }
                    signing = false
                }
                val models = plan.models()
                available = models
                expanded = !activate
                if (activate) {
                    val firstUse = withContext(Dispatchers.IO) { plan.status().welcome }
                    ui.edit(after = {
                        if (firstUse) welcome = true else finishSetup?.invoke()
                    }) {
                        ui.app.settings.all = ui.app.settings.all.afterLogin(models)
                        ui.app.lastAnswer.value = null
                    }
                }
            } catch (_: TimeoutCancellationException) { message = S.plan_failed }
            catch (e: CancellationException) { throw e }
            catch (e: Down) {
                message = if (e.line?.key in setOf(Key.BRAIN_BUSY, Key.BRAIN_CREDIT)) S.plan_limit else S.plan_failed
            } catch (_: Exception) { message = S.plan_failed }
            finally {
                signing = false
                work = null
                ui.refresh++
            }
        }
    }
    // The user already chose ChatGPT on this setup step. Don't ask them which provider a second time.
    LaunchedEffect(ready) {
        if (finishSetup != null && ready && !started) {
            started = true
            load(status?.connected != true, activate = true)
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
                ui.app.settings.all = old.copy(brain = BrainKind.NONE, model = "", sees = false, pictures = false,
                    planEffort = "", planFast = false)
                ui.app.lastAnswer.value = null
            }
            if (old.second?.chatGpt == true && old.brain != BrainKind.CHATGPT) {
                ui.app.settings.all = old.copy(second = null)
            }
            revoked = runBlocking { plan.signOut() }
        }
    }
    if (welcome && active) {
        fun dismiss() {
            welcome = false
            scope.launch {
                try { plan.welcomed() }
                catch (e: CancellationException) { throw e }
                catch (_: Exception) { ui.show(failed, failed = true) }
                ui.refresh++
                finishSetup?.invoke()
            }
        }
        AlertDialog(onDismissRequest = { dismiss() }, title = { Group(words(S.plan_active)) },
            text = { Body(words(S.quick_ready) + "\n\n" + ui.settings.model) },
            confirmButton = { Press(words(S.done)) { dismiss() } })
    }
    Card(Modifier.fillMaxWidth().found(ui, "thinking.chatgpt"), chosen = active) {
        Group(words(if (active && status?.connected == true) S.plan_active else S.plan_name))
        if (!active) Body(words(S.plan_more))
        if (message != 0) Body(words(message))
        when {
            work != null -> {
                Body(words(if (signing) S.plan_wait else S.plan_choose))
                Press(words(S.cancel), Kind.PLAIN) { work?.cancel() }
            }
            status?.connected != true -> {
                Press(words(S.plan_continue), Kind.MAIN, enabled = ready) { load(true) }
                if (status?.registered == true) Press(words(S.plan_another), Kind.PLAIN, enabled = ready) {
                    load(true, another = true)
                }
            }
            else -> {
                if (active) {
                    val title = available.find { it.id == ui.settings.model }?.title ?: ui.settings.model
                    Body(if (ui.settings.model == preferred.first()) words(S.quick_pick, title) else title)
                    PlanControls(ui)
                    if (finishSetup != null) Press(words(S.setup_continue), Kind.MAIN, enabled = ready, click = finishSetup)
                } else Press(words(S.plan_open), Kind.MAIN, enabled = ready) { load(false, activate = true) }
                if (expanded && available.isNotEmpty()) {
                    val best = recommended(available)
                    for (model in listOf(best) + available.filterNot { it.id == best.id }) {
                        val selected = active && ui.settings.model == model.id
                        ChoiceCard(if (model == best) words(S.quick_pick, model.title) else model.title, model.id, selected) {
                            if (ready && !selected) {
                                ui.change {
                                    ui.app.lastAnswer.value = null
                                    it.usePlan(model.id)
                                }
                            }
                            expanded = false
                        }
                    }
                }
                Press(words(if (message != 0) S.plan_retry else S.quick_more), Kind.PLAIN, enabled = ready) {
                    if (available.isEmpty() || message != 0) load(false, activate = !active)
                    else expanded = !expanded
                }
                if (message != 0) Press(words(S.plan_continue), enabled = ready) { load(true) }
                Press(words(S.plan_sign_out), Kind.PLAIN, enabled = ready) { signOut() }
            }
        }
        if (status?.connected == true || message == S.plan_local_only) Press(words(S.plan_manage), Kind.PLAIN) {
            try { browse("https://chatgpt.com/settings/usage") } catch (_: Exception) { message = S.plan_failed }
        }
    }
}
