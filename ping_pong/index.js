const fs = require('fs')
const http = require('http')

const file = process.env.COUNT_FILE || '/data/pingpong.txt'
const port = process.env.PORT || 3000

// Continue from the saved count, or start at 0 if there is no file yet
let counter = fs.existsSync(file) ? Number(fs.readFileSync(file, 'utf8')) : 0

// Crashes if the folder does not exist, so a missing mount is easy to spot
const save = () => fs.writeFileSync(file, String(counter))
save()

// GET /pingpong returns "pong N", then adds 1 and saves the new count
const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/pingpong') {
    const current = counter
    counter++
    save()
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(`pong ${current}\n`)
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    res.end('Not found\n')
  }
})

server.listen(port, () => console.log(`Server started in port ${port}, counter is ${counter}`))

process.on('SIGTERM', () => process.exit(0))

