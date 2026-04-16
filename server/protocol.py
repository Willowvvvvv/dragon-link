"""Dragon Link - Communication protocol definitions.

All WebSocket messages are JSON with a "type" field.
"""

# Device -> Server message types
MSG_AUDIO = "audio"        # {"type":"audio","data":"<b64>","rate":8000,"ts":int}
MSG_BUTTON = "button"      # {"type":"button","id":"A|B","action":"press|release"}
MSG_IMU = "imu"            # {"type":"imu","accel":[x,y,z],"gyro":[x,y,z],"gesture":"pat|shake|none"}
MSG_STATE = "state"        # {"type":"state","battery":int,"charging":bool,"uptime":int}
MSG_SOCIAL = "social"      # {"type":"social","nearby":["id1"]}

# Server -> Device message types
MSG_EMOTION = "emotion"    # {"type":"emotion","mood":int,"energy":int,"hunger":int}
MSG_ANIMATE = "animate"    # {"type":"animate","action":"nod|laugh|mock|think","duration":int}
MSG_EVOLVE = "evolve"      # {"type":"evolve","accessory":"doctor_hat|devil_horn|crown|none"}
MSG_HEARTBEAT = "heartbeat"  # {"type":"heartbeat","bpm":int,"intensity":float}
MSG_TEXT = "text"          # {"type":"text","content":"str","scroll":bool}
MSG_AUDIO_RESP = "audio"   # {"type":"audio","data":"<b64>","rate":int}
MSG_CONFIG = "config"      # {"type":"config","brightness":int,"color":"#hex"}

# Server internal
MSG_RESPONSE = "response"  # combined response with text+emotion+action


def make_emotion(mood: int, energy: int, hunger: int) -> dict:
    return {"type": MSG_EMOTION, "mood": mood, "energy": energy, "hunger": hunger}


def make_animate(action: str, duration: int = 2) -> dict:
    return {"type": MSG_ANIMATE, "action": action, "duration": duration}


def make_text(content: str, scroll: bool = True) -> dict:
    return {"type": MSG_TEXT, "content": content, "scroll": scroll}


def make_heartbeat(bpm: int) -> dict:
    return {"type": MSG_HEARTBEAT, "bpm": bpm, "intensity": min(1.0, bpm / 160.0)}


def make_evolve(accessory: str) -> dict:
    return {"type": MSG_EVOLVE, "accessory": accessory}
