package com.onlyterp.terppilot.bubble

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.stringResource as words
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.onlyterp.terppilot.R
import com.onlyterp.terppilot.R.string as S
import com.onlyterp.terppilot.kit.*
import terp.core.View

/** Keep the full layout for the wake notice, very large type, or an unusually narrow window. */
internal fun View.listeningStrip(widthDp: Float, heightDp: Float, fontScale: Float) =
    mode == View.Mode.LISTENING && wake != View.Wake.ARMED &&
        widthDp >= 260 && heightDp >= 112 && fontScale < 1.8f

/** The live preview never grows with the number of words. Only a tap opens the full transcript. */
@Composable internal fun ListeningStrip(
    heard: String, previous: String, waiting: Boolean, high: Dp, level: () -> Float,
    cancel: () -> Unit, done: () -> Unit, write: () -> Unit
) {
    val t = tones
    val listening = words(S.bubble_listening)
    val preview = heard.ifBlank { previous }
    val follow = heard.isBlank() && previous.isNotBlank()
    var open by remember(follow) { mutableStateOf(false) }
    val expandLabel = words(S.bubble_review)
    val shape = RoundedCornerShape(12.dp)
    Column(Modifier.fillMaxWidth().heightIn(max = high).padding(8.dp)) {
        if (open && preview.isNotBlank()) {
            Column(Modifier.weight(1f, fill = false).heightIn(max = 180.dp).verticalScroll(rememberScrollState())
                .padding(start = 10.dp, end = 10.dp, top = 6.dp, bottom = 10.dp)) {
                Text(preview, style = Type.body.written(preview), color = t.ink)
                if (follow) Press(words(S.bubble_write), sign = R.drawable.s_keyboard, click = write)
            }
        }
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            ListeningAction(R.drawable.s_close, words(S.cancel), false, cancel)
            val toggle = if (preview.isBlank()) Modifier else Modifier.keyFrame(shape).clip(shape)
                .clickable(onClickLabel = expandLabel.takeUnless { open }, role = Role.Button) { open = !open }
                .semantics {
                    if (open) collapse { open = false; true } else expand { open = true; true }
                }
            Row(Modifier.weight(1f).then(toggle).heightIn(min = 48.dp), Arrangement.spacedBy(6.dp), Alignment.CenterVertically) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.Center) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        if (roomy && !still()) LivingBars(Modifier.size(30.dp, 20.dp), apart = 5.dp, loud = level)
                        else Sign(R.drawable.s_mic, t.green, 16.dp)
                        Text(listening, Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                            color = t.green, style = Type.button, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    if (!open && preview.isNotBlank()) {
                        Text(preview, style = Type.body.written(preview), color = t.ink, maxLines = 1,
                            softWrap = false, overflow = TextOverflow.StartEllipsis)
                    }
                }
                if (preview.isNotBlank()) Sign(if (open) R.drawable.s_down else R.drawable.s_expand, t.second, 18.dp)
            }
            if (waiting) Spacer(Modifier.size(48.dp))
            else ListeningAction(R.drawable.s_check, words(S.bubble_done), true, done)
        }
    }
}

@Composable private fun ListeningAction(icon: Int, label: String, primary: Boolean, click: () -> Unit) {
    val t = tones
    val ink = if (primary) t.onAction else t.ink
    Box(Modifier.size(48.dp).keyFrame(CircleShape, ink).clip(CircleShape)
        .background(if (primary) t.action else t.neutral)
        .then(if (primary) Modifier else Modifier.border(1.dp, t.edge, CircleShape))
        .clickable(role = Role.Button, onClick = click), Alignment.Center) {
        Sign(icon, ink, 24.dp, name = label)
    }
}
