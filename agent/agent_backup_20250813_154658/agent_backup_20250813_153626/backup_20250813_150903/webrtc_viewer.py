import asyncio
import json
import logging
import os
import signal
import sys
from typing import Optional, Dict, Any

import aiohttp
import aiortc
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCDataChannel
from aiortc.contrib.media import MediaBlackhole, MediaPlayer, MediaRelay, MediaStreamTrack
from aiortc.rtcrtpsender import RTCRtpSender

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("webrtc_viewer")

class WebRTCViewer:
    def __init__(self, server_url: str, broadcast_id: str, on_disconnect=None):
        """
        Initialize WebRTC viewer for receiving screen sharing stream.
        
        Args:
            server_url: WebSocket server URL (e.g., 'ws://localhost:4000')
            broadcast_id: Unique broadcast ID to connect to
            on_disconnect: Callback when disconnected from the broadcast
        """
        self.server_url = server_url
        self.broadcast_id = broadcast_id
        self.on_disconnect = on_disconnect
        
        self.pc = None
        self.ws = None
        self.relay = None
        self.connection_attempts = 0
        self.max_connection_attempts = 5
        self.reconnect_delay = 5  # seconds
        
        # For handling graceful shutdown
        self.shutdown_event = asyncio.Event()
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.shutdown_event.set()
    
    async def connect(self):
        """Connect to the WebRTC signaling server and start the viewer."""
        while not self.shutdown_event.is_set() and self.connection_attempts < self.max_connection_attempts:
            try:
                self.connection_attempts += 1
                logger.info(f"Connecting to {self.server_url} (attempt {self.connection_attempts}/{self.max_connection_attempts})")
                
                # Connect to WebSocket server
                session = aiohttp.ClientSession()
                self.ws = await session.ws_connect(
                    f"{self.server_url}/webrtc?broadcastId={self.broadcast_id}&role=viewer",
                    heartbeat=30
                )
                
                logger.info("Connected to signaling server")
                self.connection_attempts = 0  # Reset connection attempts on successful connection
                
                # Initialize WebRTC
                await self._init_webrtc()
                
                # Main message loop
                await self._message_loop()
                
            except Exception as e:
                logger.error(f"Connection error: {e}")
                if self.ws:
                    await self.ws.close()
                    self.ws = None
                
                if self.connection_attempts >= self.max_connection_attempts:
                    logger.error("Max connection attempts reached. Giving up.")
                    break
                    
                logger.info(f"Reconnecting in {self.reconnect_delay} seconds...")
                await asyncio.sleep(self.reconnect_delay)
            
            finally:
                if self.ws:
                    await self.ws.close()
                    self.ws = None
                if self.pc:
                    await self.pc.close()
                    self.pc = None
        
        # Clean up and notify
        if self.on_disconnect:
            self.on_disconnect()
    
    async def _init_webrtc(self):
        """Initialize WebRTC peer connection."""
        self.pc = RTCPeerConnection()
        self.relay = MediaRelay()
        
        # Set up event handlers
        @self.pc.on("track")
        async def on_track(track):
            logger.info(f"Track received: {track.kind}")
            
            if track.kind == "video":
                # Here you would handle the incoming video stream
                # For example, you could display it in a window or process it
                logger.info("Video track received (not displayed in this implementation)")
                
                # Example: Just consume the track to keep the connection alive
                while True:
                    try:
                        frame = await track.recv()
                        # Process frame here if needed
                        await asyncio.sleep(0.1)  # Prevent high CPU usage
                    except Exception as e:
                        logger.error(f"Error receiving frame: {e}")
                        break
        
        @self.pc.on("iceconnectionstatechange")
        async def on_iceconnectionstatechange():
            logger.info(f"ICE connection state: {self.pc.iceConnectionState}")
            if self.pc.iceConnectionState in ["failed", "disconnected", "closed"]:
                logger.warning("ICE connection failed or disconnected")
                if self.on_disconnect:
                    self.on_disconnect()
        
        @self.pc.on("connectionstatechange")
        async def on_connectionstatechange():
            logger.info(f"Connection state: {self.pc.connectionState}")
            if self.pc.connectionState == "failed":
                logger.error("WebRTC connection failed")
                if self.on_disconnect:
                    self.on_disconnect()
    
    async def _message_loop(self):
        """Handle incoming WebSocket messages."""
        while not self.shutdown_event.is_set():
            try:
                msg = await self.ws.receive()
                
                if msg.type == aiohttp.WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    logger.debug(f"Received message: {data.get('type')}")
                    
                    if data["type"] == "offer":
                        await self._handle_offer(data)
                    elif data["type"] == "candidate":
                        await self._handle_candidate(data)
                    elif data["type"] == "broadcast_ended":
                        logger.info("Broadcast ended by admin")
                        if self.on_disconnect:
                            self.on_disconnect()
                        break
                    
                elif msg.type == aiohttp.WSMsgType.CLOSED:
                    logger.warning("WebSocket connection closed by server")
                    break
                    
                elif msg.type == aiohttp.WSMsgType.ERROR:
                    logger.error(f"WebSocket error: {self.ws.exception()}")
                    break
                    
            except Exception as e:
                logger.error(f"Error handling message: {e}")
                break
    
    async def _handle_offer(self, data: Dict[str, Any]):
        """Handle incoming offer from the server."""
        if not self.pc:
            logger.error("No peer connection available")
            return
        
        try:
            # Set remote description
            offer = RTCSessionDescription(sdp=data["sdp"], type="offer")
            await self.pc.setRemoteDescription(offer)
            
            # Create and set local description
            answer = await self.pc.createAnswer()
            await self.pc.setLocalDescription(answer)
            
            # Send answer to server
            await self.ws.send_json({
                "type": "answer",
                "sdp": self.pc.localDescription.sdp
            })
            
            logger.info("Sent answer to server")
            
        except Exception as e:
            logger.error(f"Error handling offer: {e}")
    
    async def _handle_candidate(self, data: Dict[str, Any]):
        """Handle ICE candidate from the server."""
        if not self.pc:
            logger.error("No peer connection available")
            return
        
        try:
            candidate = data.get("candidate")
            if candidate:
                await self.pc.addIceCandidate(aiortc.RTCIceCandidate(
                    sdpMid=candidate.get("sdpMid"),
                    sdpMLineIndex=candidate.get("sdpMLineIndex"),
                    candidate=candidate.get("candidate")
                ))
                logger.debug("Added ICE candidate")
                
        except Exception as e:
            logger.error(f"Error handling ICE candidate: {e}")
    
    async def close(self):
        """Close the WebRTC connection and clean up."""
        logger.info("Closing WebRTC viewer")
        self.shutdown_event.set()
        
        if self.ws:
            await self.ws.close()
            self.ws = None
            
        if self.pc:
            await self.pc.close()
            self.pc = None


async def run_viewer(server_url: str, broadcast_id: str):
    """Run the WebRTC viewer with the given parameters."""
    def on_disconnect():
        logger.info("Disconnected from broadcast")
        # You could implement reconnection logic here if needed
    
    viewer = WebRTCViewer(server_url, broadcast_id, on_disconnect)
    await viewer.connect()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="WebRTC Screen Sharing Viewer")
    parser.add_argument("--server", required=True, help="Signaling server URL (e.g., ws://localhost:4000)")
    parser.add_argument("--broadcast-id", required=True, help="Broadcast ID to connect to")
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the viewer
    try:
        asyncio.run(run_viewer(args.server, args.broadcast_id))
    except KeyboardInterrupt:
        logger.info("Viewer stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
