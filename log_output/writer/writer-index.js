const crypto = require('crypto')
const fs = require('fs')
 
const file = process.env.LOG_FILE || '/shared/log.txt'
const id = crypto.randomUUID()   // generated once, on startup
 
// Adds one line to the file. Crashes if the folder does not exist.
const write = () => {
  const line = `${new Date().toISOString()}: ${id}`
  fs.appendFileSync(file, line + '\n')
  console.log(`wrote: ${line}`)
}
 
write()
setInterval(write, 5000)
 
process.on('SIGTERM', () => process.exit(0)) 

