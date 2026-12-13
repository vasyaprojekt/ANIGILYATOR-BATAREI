# Обновление: масштаб плашки и стили Android 12 / HyperOS / One UI
from pathlib import Path
import sys

root = next((p for p in [Path("."), Path("LowBattery-src/LowBattery"), Path("LowBattery")] if (p / "app/src/main/java/ru/lowbattery").is_dir()), None)
if root is None: sys.exit("Проект не найден: запустите из корня репозитория")
src = root / "app/src/main/java/ru/lowbattery"
if (src / "ui/Styles.kt").exists(): sys.exit("Обновление уже установлено")

patches = {
"settings/Settings.kt": [
 ('data class Config(', 'enum class PopupStyle(val label: String) { EXPRESSIVE("Expressive"), ANDROID12("Android 12"), HYPEROS("HyperOS"), ONEUI("One UI") }\n\ndata class Config('),
 ('val monitoring: Boolean\n', 'val monitoring: Boolean,\n    val style: PopupStyle = PopupStyle.ANDROID12, val scale: Float = 1f\n'),
 ('getBoolean("monitoring", false)\n', 'getBoolean("monitoring", false),\n            PopupStyle.entries[getInt("style", 1)], getFloat("scale", 1f)\n'),
 ('putBoolean("monitoring", config.monitoring)', 'putBoolean("monitoring", config.monitoring)\n            putInt("style", config.style.ordinal); putFloat("scale", config.scale)')],
"ui/WarningSheet.kt": [
 ('contentAlignment = Alignment.BottomCenter', 'contentAlignment = if (Store.ui.style == PopupStyle.ANDROID12) Alignment.Center else Alignment.BottomCenter'),
 ('{ WarningCard(level, percent, motion, onDismiss, onSaver) }', '{ StyledCard(level, percent, motion, onDismiss, onSaver) }'),
 ('private fun WarningCard', 'fun WarningCard')],
"ui/Laboratory.kt": [
 ('Text("Фон"); Chips', 'Text("Стиль"); Chips(PopupStyle.entries, Store.ui.style, { it.label }) { Store.update { copy(style = it) }; shown = true }\n            Text("Масштаб плашки: ${(Store.ui.scale * 100).roundToInt()}%")\n            Slider(Store.ui.scale, { Store.update { copy(scale = it) } }, valueRange = 0.7f..1.3f)\n            Text("Фон"); Chips')],
}

styles = '''package ru.lowbattery.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.*
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.*
import ru.lowbattery.settings.*

@Composable
fun StyledCard(level: Level, percent: Int, motion: Motion, onDismiss: () -> Unit, onSaver: () -> Unit) {
    val d = LocalDensity.current
    val scale = Store.ui.scale
    CompositionLocalProvider(LocalDensity provides Density(d.density * scale, d.fontScale)) {
        when (Store.ui.style) {
            PopupStyle.EXPRESSIVE -> WarningCard(level, percent, motion, onDismiss, onSaver)
            else -> SystemCard(Store.ui.style, level, percent, onDismiss, onSaver)
        }
    }
}

@Composable
private fun SystemCard(style: PopupStyle, level: Level, percent: Int, onDismiss: () -> Unit, onSaver: () -> Unit) {
    val t = Store.ui.level(level).texts
    val scheme = MaterialTheme.colorScheme
    val dark = scheme.surface.red < .5f
    val red = accent(Level.CRIT, dark)
    val hyper = style == PopupStyle.HYPEROS
    val oneUi = style == PopupStyle.ONEUI
    val blue = Color(if (oneUi) 0xFF0072DE else 0xFF0D84FF)
    val background = when {
        hyper -> if (dark) Color(0xFF242424) else Color.White
        oneUi -> if (dark) Color(0xFF252528) else Color(0xFFFCFCFF)
        else -> scheme.surfaceContainerHigh
    }
    val foreground = scheme.onSurface
    val align = if (oneUi) TextAlign.Start else TextAlign.Center
    Surface(
        Modifier.navigationBarsPadding().padding(if (hyper) 8.dp else 16.dp).widthIn(max = 420.dp).fillMaxWidth(),
        shape = RoundedCornerShape(if (hyper) 36.dp else if (oneUi) 26.dp else 28.dp),
        color = background, contentColor = foreground
    ) {
        Column(Modifier.verticalScroll(rememberScrollState()).padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            if (hyper) {
                Box(Modifier.size(120.dp, 56.dp).clip(RoundedCornerShape(10.dp)).background(red.copy(alpha = .12f)).padding(8.dp)) {
                    Box(Modifier.fillMaxHeight().width((104 * percent / 100f).coerceAtLeast(10f).dp).clip(RoundedCornerShape(4.dp)).background(red))
                }
                Spacer(Modifier.height(28.dp))
            } else if (!oneUi) {
                Box(Modifier.size(14.dp, 4.dp).background(red))
                Box(Modifier.size(24.dp, 34.dp).border(3.dp, red, RoundedCornerShape(5.dp)), contentAlignment = Alignment.Center) {
                    Text("!", color = red, fontWeight = FontWeight.Bold)
                }
                Spacer(Modifier.height(16.dp))
            }
            Text(t.title, Modifier.fillMaxWidth(), textAlign = align, style = MaterialTheme.typography.titleLarge,
                color = if (level == Level.CRIT) red else foreground)
            Spacer(Modifier.height(12.dp))
            Text(t.message.replace("{pct}", "$percent"), Modifier.fillMaxWidth(), textAlign = align, color = scheme.onSurfaceVariant)
            Spacer(Modifier.height(24.dp))
            Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                val button = Modifier.weight(1f).fillMaxHeight().heightIn(min = 48.dp)
                when {
                    hyper -> {
                        Button(onDismiss, button, colors = ButtonDefaults.buttonColors(containerColor = foreground.copy(alpha = .08f), contentColor = foreground)) { Text(t.dismiss, textAlign = TextAlign.Center) }
                        Button(onSaver, button, colors = ButtonDefaults.buttonColors(containerColor = blue, contentColor = Color.White)) { Text(t.saver, textAlign = TextAlign.Center) }
                    }
                    oneUi -> {
                        TextButton(onDismiss, button) { Text(t.dismiss, color = foreground, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center) }
                        Box(Modifier.size(1.dp, 20.dp).background(foreground.copy(alpha = .2f)))
                        TextButton(onSaver, button) { Text(t.saver, color = if (dark) Color(0xFF6AB7FF) else blue, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center) }
                    }
                    else -> {
                        OutlinedButton(onDismiss, button) { Text(t.dismiss, textAlign = TextAlign.Center) }
                        Button(onSaver, button) { Text(t.saver, textAlign = TextAlign.Center) }
                    }
                }
            }
        }
    }
}
'''

new = {}
for name, changes in patches.items():
    text = (src / name).read_text()
    for old, repl in changes:
        if text.count(old) != 1: sys.exit(f"Не найдено место в {name}: {old!r}. Ничего не изменено.")
        text = text.replace(old, repl)
    new[name] = text
for name, text in new.items(): (src / name).write_text(text)
(src / "ui/Styles.kt").write_text(styles)
print("Готово. Теперь соберите APK:")
print(f"bash {root / 'build.sh'}")
