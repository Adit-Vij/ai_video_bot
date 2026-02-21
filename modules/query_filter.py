import json
from modules.local_llm import local_llm


def filter_queries(topic, queries):

    prompt = f"""
Topic: {topic}

Queries:
{json.dumps(queries, indent=2)}

Task:
Remove all queries that are NOT visually relevant to the topic.
Remove vague or generic queries.
Return ONLY a JSON list of the good queries.
No explanation.
"""

    try:
        out = local_llm(prompt)

        # Extract JSON
        start = out.find("[")
        end = out.rfind("]") + 1

        cleaned = out[start:end]

        return json.loads(cleaned)

    except Exception as e:

        print("[!] Local LLM filter failed, using raw queries")
        print(e)

        return queries