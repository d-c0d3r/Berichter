import { computed, ref, shallowReactive, onBeforeUnmount } from 'vue';
import { isWeekend, todayWorkday, validDay } from '../lib/dates';
import { MAX_NOTES, getReport, request, readGenerated, message, aborted } from '../lib/api';

export function useReport(onSaved: (key: string) => Promise<void>) {
  const day = ref(todayWorkday());
  const notes = ref('');   // left textarea: user input or AI draft
  const saved = ref('');   // last text confirmed in DB, shown on the right
  const ai = ref(false);
  const loading = ref(false);
  const generating = ref(false);
  const saving = ref(false);
  const status = ref('');
  const error = ref('');
  const absenceTypes = ref<string[]>([]);
  const absenceType = ref('');

  const drafts = shallowReactive(new Map<string, string>());
  let dayController: AbortController | undefined;
  let genController: AbortController | undefined;
  let saveController: AbortController | undefined;
  let revision = 0;

  const busy = computed(() => generating.value || saving.value);
  const length = computed(() => Array.from(notes.value).length);
  const bypass = computed(() => ['urlaub', 'krankmeldung'].includes(notes.value.trim().toLowerCase()));
  const useAI = computed(() => ai.value && !bypass.value);

  const hasAbsence = computed(() => absenceType.value !== '');
  const ready = computed(() => !busy.value && !loading.value && !!notes.value.trim() && length.value <= MAX_NOTES);
  const canGenerate = computed(() => ready.value && useAI.value && !hasAbsence.value);
  const canSave = computed(() =>
    !busy.value && !loading.value && !isWeekend(day.value) &&
    (hasAbsence.value || (ready.value && notes.value.trim() !== saved.value))
  );

  async function loadAbsenceTypes() {
    try {
      const body = await (await request('/reports/absence-types')).json();
      if (Array.isArray(body?.absence_types)) absenceTypes.value = body.absence_types;
    } catch {
      absenceTypes.value = [];
    }
  }
  void loadAbsenceTypes();

  function setNotes(value: string) {
    notes.value = value;
    if (value.trim() === saved.value) drafts.delete(day.value);
    else drafts.set(day.value, value);
  }

  async function select(key: string) {
    if (busy.value || !validDay(key)) return;
    const version = ++revision;
    dayController?.abort();
    const controller = new AbortController();
    dayController = controller;
    day.value = key;
    absenceType.value = '';
    notes.value = drafts.get(key) ?? '';
    saved.value = '';
    error.value = '';
    loading.value = true;
    status.value = 'Bericht wird geladen …';
    try {
      const report = await getReport(key, controller.signal);
      if (version !== revision) return;
      saved.value = report?.content || '';
      const draft = drafts.get(key);
      if (draft === undefined) notes.value = saved.value;
      else if (draft.trim() === saved.value) drafts.delete(key);
      status.value = report ? 'Aus Datenbank geladen' : 'Noch kein Bericht gespeichert';
    } catch (e) {
      if (version === revision && !aborted(e)) {
        error.value = message(e);
        status.value = 'Ladefehler';
      }
    } finally {
      if (version === revision) loading.value = false;
    }
  }

  // AI preview: streams into the left textarea, saves nothing.
  async function generate() {
    if (!canGenerate.value) return;
    const input = notes.value.trim();
    const previous = notes.value;
    const controller = new AbortController();
    genController = controller;
    generating.value = true;
    error.value = '';
    status.value = 'Verbindung wird hergestellt …';
    try {
      const params = new URLSearchParams({ use_ai: String(useAI.value) });
      const response = await request(`/reports/generate?${params}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input),
        signal: controller.signal
      });
      status.value = 'Bericht wird geschrieben …';
      notes.value = '';
      const output = (await readGenerated(response, text => { notes.value = text; })).trim();
      if (!output) throw new Error('Der Server hat keinen Text zurückgegeben.');
      setNotes(output);
      status.value = 'Vorschau bereit · noch nicht gespeichert';
    } catch (e) {
      notes.value = previous;
      error.value = aborted(e) ? '' : message(e);
      status.value = aborted(e) ? 'Gestoppt · nicht gespeichert' : 'Fehler beim Generieren';
    } finally {
      generating.value = false;
      genController = undefined;
    }
  }

  // Saves the left textarea as is (with or without AI preview).
  async function save() {
    if (!canSave.value) return;
    const key = day.value;
    const absence = absenceType.value;
    const text = absence ? '' : notes.value.trim();
    const controller = new AbortController();
    saveController = controller;
    saving.value = true;
    error.value = '';
    status.value = 'Wird gespeichert …';
    try {
      const params = new URLSearchParams({ target_date: key });
      if (absence) params.set('absence_type', absence);
      await request(`/reports/?${params}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(text),
        signal: controller.signal
      });
      status.value = 'Speicherung wird geprüft …';
      const report = await getReport(key, controller.signal);
      if (!report || (!absence && report.content !== text)) throw new Error('Speicherung nicht bestätigt. Text als Sicherung kopieren.');
      saved.value = report.content;
      notes.value = report.content;
      drafts.delete(key);
      absenceType.value = '';
      status.value = 'In Datenbank gespeichert';
    } catch (e) {
      status.value = aborted(e) ? 'Gestoppt · Speicherung nicht bestätigt' : 'Fehler · Speicherung nicht bestätigt';
      error.value = aborted(e)
        ? 'Der Abbruch bestätigt nicht, ob der Bericht gespeichert wurde. Text bei Bedarf kopieren.'
        : message(e);
    } finally {
      saving.value = false;
      saveController = undefined;
      await onSaved(key);
    }
  }

  function stop() {
    genController?.abort();
    saveController?.abort();
  }

  function beforeUnload(event: BeforeUnloadEvent) {
    if (busy.value || drafts.size) {
      event.preventDefault();
      event.returnValue = '';
    }
  }
  window.addEventListener('beforeunload', beforeUnload);
  onBeforeUnmount(() => {
    dayController?.abort();
    genController?.abort();
    saveController?.abort();
    window.removeEventListener('beforeunload', beforeUnload);
  });

  return {
    day, notes, saved, ai, loading, generating, saving, busy, status, error,
    absenceTypes, absenceType,
    length, bypass, useAI, canGenerate, canSave,
    select, generate, save, stop, edit: setNotes
  };
}
export type ReportState = ReturnType<typeof useReport>;
