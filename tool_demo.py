import json

import llm
import tools

messages = [
    {
        "role": "system",
        "content": (
            "You are a careful news editor. Use simple English. "
            "Read the page with the tool before you answer. Do not guess."
        ),
    },
    {
        "role": "user",
        "content": "What is this page about? Answer in 2 sentences. https://go.dev/blog/llm-era",
    },
]

# Round 1: the model decides if it needs a tool
message = llm.chat(messages, tools=tools.TOOLS)

if not message.tool_calls:
    print("The model did not call a tool. Its answer:\n", message.content)
    raise SystemExit

# Keep the model's request in the conversation
messages.append({
    "role": "assistant",
    "content": message.content or "",
    "tool_calls": [
        {
            "id": call.id,
            "type": "function",
            "function": {"name": call.function.name, "arguments": call.function.arguments},
        }
        for call in message.tool_calls
    ],
})

# Run each requested tool and send back the result
for call in message.tool_calls:
    arguments = json.loads(call.function.arguments)  # the arguments come as JSON text
    print(f"Model asked: {call.function.name}({arguments})")
    result = tools.run_tool(call.function.name, arguments)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

# Round 2: the model answers with the real page text
final = llm.chat(messages, tools=tools.TOOLS)
print("\nFinal answer:\n", final.content)