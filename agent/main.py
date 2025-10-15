import asyncio, logging, os, websockets, json
from adapters.firewall import FirewallAdapter
from utils.logging_setup import setup_logging
from adapters.voice.tts import VoiceTeller
from adapters.voice.wake import VoiceAssistant

AGENT_ID = os.getenv("ARGUS_AGENT_ID","agent-001")
SERVER_WS = os.getenv("ARGUS_SERVER_WS","ws://localhost:8000/ws/agents/")

setup_logging("INFO"); log=logging.getLogger("argus.agent")
fw=FirewallAdapter(); voice=VoiceTeller(); assistant=VoiceAssistant(voice); assistant.start()

async def heartbeat(ws):
    while True:
        await ws.send(json.dumps({"type":"heartbeat"})); await asyncio.sleep(10)

async def main():
    url=SERVER_WS+AGENT_ID
    async with websockets.connect(url, ping_interval=20) as ws:
        asyncio.create_task(heartbeat(ws))
        while True:
            msg=await ws.recv(); data=json.loads(msg)
            if data["type"]=="BLOCK_IP": fw.block_ip(data["ip"]); voice.say(f"IP {data['ip']} bloqueada")

if __name__=="__main__": asyncio.run(main())
