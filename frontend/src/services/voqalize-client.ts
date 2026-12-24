import {
  PipecatClient,
  RTVIEvent,
} from "@pipecat-ai/client-js"
import { createVoqalizeTransport } from "@voqalize/client-transport"

let client: PipecatClient | null = null
let transport: ReturnType<typeof createVoqalizeTransport> | null = null

let onUICommand: ((command: string, payload: unknown) => void) | null = null

export function initVoqalizeClient(
  onCommand: (command: string, payload: unknown) => void,
): void {
  onUICommand = onCommand
}

export function getVoqalizeClient(): PipecatClient | null {
  return client
}

export async function startVoqalizeSession(connectParams: unknown): Promise<void> {
  if (client) {
    return
  }

  transport = createVoqalizeTransport({ keepAcrossPageLoads: true })
  client = new PipecatClient({
    transport,
    enableMic: true,
  })

  client.on(RTVIEvent.UICommand, ((event: { command: string; payload: unknown }) => {
    const { command, payload } = event
    onUICommand?.(command, payload)
  }) as any)

  client.on(RTVIEvent.BotReady, () => {
    console.log("Voqalize bot ready")
  })

  const params = connectParams as {
    webrtc_request_params: { endpoint: string; headers: Record<string, string> }
    session_id: string
  }

  const headers = new Headers(params.webrtc_request_params.headers)
  const connectParamsWithHeaders = {
    ...params,
    webrtc_request_params: {
      ...params.webrtc_request_params,
      headers,
    },
  }

  await client.connect(connectParamsWithHeaders)
}

export async function endVoqalizeSession(): Promise<void> {
  if (client) {
    client.disconnectBot()
    await client.disconnect()
    client = null
    transport = null
    onUICommand = null
  }
}

export function isVoqalizeConnected(): boolean {
  return client !== null
}
