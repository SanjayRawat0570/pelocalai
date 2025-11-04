import React, { useEffect, useRef, useState } from 'react'

const WS_URL = 'ws://localhost:8000/ws'

export default function App() {
  const [isRecording, setIsRecording] = useState(false)
  const [transcripts, setTranscripts] = useState([])
  const wsRef = useRef(null)
  const mediaRecorderRef = useRef(null)

  useEffect(() => {
    wsRef.current = new WebSocket(WS_URL)
    wsRef.current.binaryType = 'arraybuffer'
    wsRef.current.onopen = () => console.log('WS open')
    wsRef.current.onmessage = (ev) => {
      try {
        const obj = JSON.parse(ev.data)
        if (obj.type === 'transcript') {
          setTranscripts((s) => [...s, { text: obj.text, lang: obj.language }])
        }
      } catch (e) {
        console.warn('ws msg parse', e)
      }
    }
    wsRef.current.onclose = () => console.log('WS closed')

    return () => {
      if (wsRef.current) wsRef.current.close()
    }
  }, [])

  const startRecording = async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      alert('getUserMedia not supported')
      return
    }

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    // Use MediaRecorder to create small audio blobs
    const options = { mimeType: 'audio/webm' }
    const mr = new MediaRecorder(stream, options)
    mediaRecorderRef.current = mr

    mr.addEventListener('dataavailable', async (e) => {
      if (e.data && e.data.size > 0) {
        const ab = await e.data.arrayBuffer()
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
          wsRef.current.send(ab)
        }
      }
    })

    mr.addEventListener('stop', () => {
      try {
        stream.getTracks().forEach((t) => t.stop())
      } catch (e) {}
    })

    // collect short blobs to enable near-real-time transcription
    mr.start(700) // emit every 700ms
    setIsRecording(true)
  }

  const stopRecording = () => {
    setIsRecording(false)
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
    }
  }

  return (
    <div className="container">
      <h1>Speech to Text (Local Whisper)</h1>
      <div className="controls">
        {!isRecording ? (
          <button onClick={startRecording} className="start">Start Recording</button>
        ) : (
          <button onClick={stopRecording} className="stop">Stop Recording</button>
        )}
      </div>

      <div className="transcripts">
        <h2>Transcripts</h2>
        {transcripts.length === 0 && <p>No transcripts yet. Speak after starting recording.</p>}
        <ul>
          {transcripts.map((t, i) => (
            <li key={i}>
              <strong>{t.lang ?? 'auto'}</strong>: {t.text}
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
