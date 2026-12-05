<script setup lang="ts">
import { ref, onBeforeUnmount, nextTick } from 'vue';
import { dayKey, dateLabel, shiftWorkday, isWeekend, todayWorkday, validDay } from '../lib/dates';
import { MAX_NOTES } from '../lib/api';
import { copyText } from '../lib/clipboard';
import Icon from './Icon.vue';
import Modal from './Modal.vue';

const props = defineProps<{
  day: string;
  notes: string;
  saved: string;
  ai: boolean;
  useAi: boolean;
  bypass: boolean;
  loading: boolean;
  generating: boolean;
  saving: boolean;
  busy: boolean;
  status: string;
  error: string;
  length: number;
  canGenerate: boolean;
  canSave: boolean;
  absenceTypes: string[];
  absenceType: string;
}>();
const emit = defineEmits<{
  select: [key: string];
  edit: [text: string];
  toggle: [];
  generate: [];
  save: [];
  stop: [];
  absence: [value: string];
}>();

function step(offset: number) {
  // ±7 days = ±5 workdays (same weekday)
  const workdays = offset === 7 ? 5 : offset === -7 ? -5 : offset;
  emit('select', shiftWorkday(props.day, workdays));
}

function pick(event: Event) {
  const input = event.target as HTMLInputElement;
  if (!validDay(input.value)) return;
  const key = isWeekend(input.value) ? shiftWorkday(input.value, 1) : input.value;
  input.value = key;
  emit('select', key);
}

const copySnapshot = ref('');
const copied = ref(false),
  manual = ref(false),
  copyArea = ref<HTMLTextAreaElement>(),
  noteArea = ref<HTMLTextAreaElement>();
let timer: ReturnType<typeof setTimeout> | undefined;
async function copy() {
  if (!props.saved) return;
  if (await copyText(props.saved)) {
    copied.value = true;
    clearTimeout(timer);
    timer = setTimeout(() => copied.value = false, 1500);
  } else {
    copySnapshot.value = props.saved;
    manual.value = true;
    await nextTick();
    copyArea.value?.focus();
    copyArea.value?.select();
  }
}
function focus() {
  noteArea.value?.focus({ preventScroll: true });
}
defineExpose({ focus });
onBeforeUnmount(() => clearTimeout(timer));
</script>
<template>
<div class="report-view">
<section class="card editor" aria-labelledby="day-title">
 <div class="row heading">
<div>
<h2 id="day-title">{{day===dayKey()?'Heute':'Ausgewählter Tag'}}</h2>
<p class="greeting">{{dateLabel(day)}}</p>
</div>
 <div class="date-controls">
<div class="date-navigation" role="group" aria-label="Datum wechseln">
<button v-for="offset in [-7,-1]" :key="offset" type="button" :disabled="busy" :aria-label="`${Math.abs(offset)} Tage zurück`" @click="step(offset)">{{offset===-7?'−7':'−1'}}</button>
 <input type="date" aria-label="Berichtsdatum" :value="day" :disabled="busy" @change="pick">
 <button v-for="offset in [1,7]" :key="offset" type="button" :disabled="busy" :aria-label="`${offset} Tage weiter`" @click="step(offset)">+{{offset}}</button>
 <button id="today" type="button" :disabled="busy||day===todayWorkday()" @click="emit('select',todayWorkday())">Heute</button>
 </div>
</div>
</div>
<div class="workspace">
  <div class="compose-pane">
    <div class="ai-panel" :data-state="useAi?'on':'off'">
      <div class="ai-description">
        <span class="ai-orb"><Icon name="ai"/></span>
        <div>
          <h2 id="ai-label">Mit KI formulieren</h2>
          <p id="ai-status">{{bypass?'Urlaub / Krankmeldung · ohne KI':ai?'Notizen automatisch ausformulieren':'Text unverändert speichern'}}</p>
        </div>
      </div>
      <button class="ai-switch" type="button" role="switch" :aria-checked="ai" aria-labelledby="ai-label" aria-describedby="ai-status" :disabled="busy" @click="emit('toggle')">
        <span class="ai-switch-thumb"/>
      </button>
    </div>
    <div class="absence-select">
         <label for="absence">Abwesenheit</label>
         <select id="absence" :value="absenceType" :disabled="busy" @change="emit('absence', ($event.target as HTMLSelectElement).value)">
           <option value="">Keine – normaler Arbeitstag</option>
           <option v-for="t in absenceTypes" :key="t" :value="t">{{ t }}</option>
         </select>
    </div>
    <label class="notes-label" for="notes">{{day===dayKey()?'Was hast du heute gemacht?':'Was hast du an diesem Tag gemacht?'}}</label>
    <textarea id="notes" ref="noteArea" :value="notes" :disabled="busy || !!absenceType" aria-describedby="notes-length editor-limit-warning" placeholder="Zum Beispiel:&#10;Linux-Server eingerichtet&#10;DNS-Fehler untersucht&#10;Ergebnisse dokumentiert" @input="emit('edit',($event.target as HTMLTextAreaElement).value)"/>
    <div class="row hint">
      <span>Entwurf nur in diesem Tab</span>
      <span id="notes-length" :class="{danger:length>MAX_NOTES}">{{length}} / {{MAX_NOTES}}</span>
    </div>
    <p v-if="length>MAX_NOTES" id="editor-limit-warning" class="error" role="status">Mehr als {{MAX_NOTES}} Zeichen: Das Backend erlaubt keine längeren Eingaben. Der Text wird nicht gekürzt.</p>
  </div>

  <div class="preview-pane">
    <div class="row">
      <h2>Gespeicherter Bericht</h2>
      <button type="button" :disabled="!saved" @click="copy"><Icon name="copy"/>{{copied?'Kopiert':'Kopieren'}}</button>
    </div>
    <div class="report" :class="{empty:!saved}" :aria-busy="loading||busy">{{saved||(loading?'Bericht wird geladen …':'Für diesen Tag ist noch kein Bericht gespeichert.')}}</div>
  </div>

  <footer class="workspace-footer">
    <span role="status" class="muted">{{status}}</span>
    <div class="actions">
        <button v-if="useAi" type="button" :disabled="!canGenerate" @click="emit('generate')">{{generating?'Wird erstellt …':'Mit KI formulieren'}}</button>
        <button class="primary" type="button" :disabled="!canSave" @click="emit('save')">{{saving?'Wird gespeichert …':'Bericht speichern'}}</button>
        <button v-if="busy" type="button" @click="emit('stop')">Stoppen</button>
    </div>
  </footer>
  <p v-if="error" class="error footer-error" role="alert">{{error}}</p>
</div>
</section>
<Modal :open="manual" title="Bericht kopieren" @opened="copyArea?.focus();copyArea?.select()" @close="manual=false">
<p class="muted">Automatisches Kopieren ist nicht verfügbar. Text auswählen und mit Strg+C / ⌘C oder dem Kontextmenü kopieren.</p>
<textarea ref="copyArea" :value="copySnapshot" readonly aria-label="Bericht zum Kopieren"/>
<button type="button" @click="copyArea?.focus();copyArea?.select()">Text auswählen</button>
</Modal>
</div>
</template>
