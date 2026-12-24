"""Extract the conversational text from occasional model formatting wrappers."""
import json,re

def normalize_reply(reply):
 reply=reply.strip()
 if reply.startswith('```'):
  reply=re.sub(r'^```(?:json)?\s*|\s*```$','',reply).strip()
 for _ in range(2):
  try:value=json.loads(reply)
  except (ValueError,TypeError):break
  if isinstance(value,dict):
   value=next((value[key] for key in ('reply','response','answer') if isinstance(value.get(key),str)),None)
  if not isinstance(value,str) or not value.strip():break
  reply=value.strip()
 return reply[:1024]
