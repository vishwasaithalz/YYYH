/** Global shortcuts that preserve browser and assistive technology key combinations. */
export type ShortcutKey = Pick<KeyboardEvent, 'key' | 'ctrlKey' | 'metaKey' | 'altKey' | 'isComposing'>;

/** Allow Ctrl+K or Command+K inside any field; allow slash only outside editable fields. */
export function shouldFocusGlobalSearch(event: ShortcutKey, isEditing: boolean): boolean {
  if (event.isComposing || event.altKey) return false;
  const commandK = (event.ctrlKey !== event.metaKey) && event.key.toLowerCase() === 'k';
  const slash = !isEditing && !event.ctrlKey && !event.metaKey && event.key === '/';
  return commandK || slash;
}

/** Single-letter shortcuts must never intercept modified keyboard commands. */
export function isPlainShortcut(event: ShortcutKey, key: string): boolean {
  return !event.isComposing && !event.ctrlKey && !event.metaKey && !event.altKey
    && event.key.toLowerCase() === key.toLowerCase();
}
