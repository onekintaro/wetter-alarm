import { mkdir, copyFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { join } from 'node:path'

const root = fileURLToPath(new URL('../', import.meta.url))
const output = join(root, 'docs', 'public')
await mkdir(output, { recursive: true })
await copyFile(join(root, 'logo.png'), join(output, 'logo.png'))
