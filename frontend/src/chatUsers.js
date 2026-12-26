// Reads the sender names straight from the export, so the person list shows without waiting for the server.
// Must follow the same rules as preprocessor.py (date pattern, then the first ": " ends the sender name).
const STAMP = /\d{1,2}\/\d{1,2}\/\d{2,4},\s\d{1,2}:\d{2}\s-\s/

export function chatUsers(text) {
  const messages = text.split(STAMP).slice(1)
  if (!messages.length) throw new Error('No messages found. Please choose a WhatsApp chat export (.txt).')
  for (const [, month, year] of text.matchAll(/\d{1,2}\/(\d{1,2})\/(\d{2,4}),\s\d{1,2}:\d{2}\s-\s/g)) {
    if (year.length !== 4 || month < 1 || month > 12) throw new Error('Could not read this chat file: dates must look like 31/12/2025.')
  }
  const users = new Set()
  for (const m of messages) {
    const end = m.slice(1).search(/:\s/)
    if (end >= 0) users.add(m.slice(0, end + 1))
  }
  users.delete('group_notification')
  return ['Overall', ...[...users].sort()]
}
