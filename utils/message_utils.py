from typing import List, Dict, Any
import json

def construct_llm_messages(payload: Dict[str, Any], default_system_prompt: str = "") -> List[Dict[str, Any]]:
    """
    Constructs messages for LLM.
    Logic: 
      1. If 'messages' provided -> Use them.
      2. Else -> Dump ENTIRE valid payload as a single user message.
    """
    
    # 1. Pass-through mode
    if "messages" in payload and isinstance(payload["messages"], list):
        messages = payload["messages"]
        
        # Check if there's already a system message
        has_system = any(msg.get("role") == "system" for msg in messages if isinstance(msg, dict))
        
        # If no system message and we have a default, prepend it
        if not has_system and default_system_prompt:
            messages = [{"role": "system", "content": default_system_prompt}] + messages
            
        return messages

    # 2. Dumb Mode: Payload IS the prompt.
    # Clean up internal keys we don't want the LLM to see
    ignored_keys = {"request_id", "system", "system_prompt", "messages"}
    clean_data = _deep_clean(payload, ignored_keys)
    
    # Dump to string
    content = _to_json_string(clean_data)
    
    messages = []
    
    # System prompt: Use from payload, or use default
    sys_prompt = payload.get("system_prompt") or payload.get("system") or default_system_prompt
    if isinstance(sys_prompt, str) and sys_prompt:
        messages.append({"role": "system", "content": sys_prompt})
        
    # User message (only if content exists)
    if len(content) > 2: # "{}" is 2 chars
        messages.append({"role": "user", "content": content})

    return messages

def _deep_clean(data: Any, keys: set) -> Any:
    """Recursively removes specific keys from dicts."""
    if isinstance(data, dict):
        return {
            k: _deep_clean(v, keys) 
            for k, v in data.items() 
            if k not in keys
        }
    if isinstance(data, list):
        return [_deep_clean(i, keys) for i in data]
    return data

def _to_json_string(val: Any) -> str:
    """Safe dumper."""
    if isinstance(val, str): return val
    try: return json.dumps(val, ensure_ascii=False)
    except: return str(val)
