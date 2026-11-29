export function dayKey(value: Date = new Date()): string {
  return [value.getFullYear(), String(value.getMonth() + 1).padStart(2, "0"), String(value.getDate()).padStart(2, "0")].join("-");
}
export function validDay(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return false;
  }
  const parsed = new Date(`${value}T12:00:00`);
  return !Number.isNaN(parsed.getTime()) && dayKey(parsed) === value;
}
export function shiftDay(key: string, days: number): string {
  const value = new Date(`${key}T12:00:00`);
  value.setDate(value.getDate() + days);
  return dayKey(value);
}
export function monday(key: string): string {
  const value = new Date(`${key}T12:00:00`);
  return shiftDay(key, -((value.getDay() + 6) % 7));
}
export function dateLabel(key: string): string {
  return new Date(`${key}T12:00:00`).toLocaleDateString("de-DE", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric"
  });
}
export function shortDate(key: string): string {
  return new Date(`${key}T12:00:00`).toLocaleDateString("de-DE");
}

export function weekEnd(mondayKey: string): string {
  return shiftDay(mondayKey, 4);
}

export function isWeekend(key: string): boolean {
  const day = new Date(`${key}T12:00:00`).getDay();
  return day === 0 || day === 6;
}

export function shiftWorkday(key: string, offset: number): string {
  const dir = offset < 0 ? -1 : 1;
  let steps = Math.abs(offset);
  let result = key;
  while (steps > 0) {
    result = shiftDay(result, dir);
    if (!isWeekend(result)) steps--;
  }
  return result;
}

export function todayWorkday(): string {
  const today = dayKey();
  return isWeekend(today) ? shiftWorkday(today, -1) : today;
}
