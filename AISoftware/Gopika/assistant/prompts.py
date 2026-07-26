"""
Prompt Library
==============
A core deliverable of this Prompt Engineering project.

For every function the AI Assistant supports, we provide THREE distinct,
well-crafted prompts that vary in length, specificity, tone and context.
These prompt templates are what actually get sent to the language model
(when an API key is configured) and are also showcased in the UI so that
reviewers can see the prompt-engineering work behind each feature.

`{input}` is replaced with the user's text at runtime.
"""

PROMPT_LIBRARY = {
    "qa": {
        "label": "Answer Questions",
        "icon": "❓",
        "description": "Ask a factual question and get a clear, accurate answer.",
        "placeholder": "e.g. What is the capital of France?",
        "prompts": [
            {
                "name": "Direct & Concise",
                "style": "Short, specific, factual",
                "template": (
                    "You are a knowledgeable assistant. Answer the following "
                    "question accurately and concisely in 1-2 sentences.\n\n"
                    "Question: {input}"
                ),
            },
            {
                "name": "Explain Like a Teacher",
                "style": "Detailed, educational tone",
                "template": (
                    "Act as a patient teacher. Answer the question below and "
                    "add one sentence of helpful context so the reader truly "
                    "understands it.\n\nQuestion: {input}"
                ),
            },
            {
                "name": "Three Key Facts",
                "style": "Structured, list format",
                "template": (
                    "Provide three accurate, interesting facts that answer or "
                    "relate to the following question. Present them as a short "
                    "bulleted list.\n\nQuestion: {input}"
                ),
            },
        ],
    },
    "summarize": {
        "label": "Summarize Text",
        "icon": "📝",
        "description": "Paste an article or paragraph and get the key points.",
        "placeholder": "Paste the text or article you want summarized here...",
        "prompts": [
            {
                "name": "Brief Overview",
                "style": "One-paragraph gist",
                "template": (
                    "Summarize the following text in a single short paragraph "
                    "that captures the main idea.\n\nText: {input}"
                ),
            },
            {
                "name": "Main Points (Bullets)",
                "style": "Bulleted key points",
                "template": (
                    "Read the text below and extract the main points as a "
                    "concise bulleted list.\n\nText: {input}"
                ),
            },
            {
                "name": "TL;DR (One Line)",
                "style": "Ultra-short summary",
                "template": (
                    "Give a one-sentence TL;DR summary of the following "
                    "text.\n\nText: {input}"
                ),
            },
        ],
    },
    "creative": {
        "label": "Generate Creative Content",
        "icon": "🎨",
        "description": "Get a short story, poem, or idea from a theme you provide.",
        "placeholder": "e.g. a dragon and a princess  /  autumn  /  a sci-fi novel idea",
        "prompts": [
            {
                "name": "Short Story",
                "style": "Narrative, imaginative",
                "template": (
                    "Write a short, engaging story (a few paragraphs) based on "
                    "this theme: {input}. Give it a clear beginning, middle and "
                    "end."
                ),
            },
            {
                "name": "Poem",
                "style": "Lyrical, expressive",
                "template": (
                    "Write a short, evocative poem inspired by: {input}. Use "
                    "vivid imagery."
                ),
            },
            {
                "name": "Idea Spark",
                "style": "Concept pitch",
                "template": (
                    "Generate one original, creative idea (a story, novel, or "
                    "concept) based on: {input}. Describe it in 2-3 sentences."
                ),
            },
        ],
    },
    "advice": {
        "label": "Get Advice",
        "icon": "💡",
        "description": "Ask for practical tips on a topic.",
        "placeholder": "e.g. tips for studying effectively",
        "prompts": [
            {
                "name": "Actionable Tips",
                "style": "Practical checklist",
                "template": (
                    "Give practical, actionable advice on the following topic "
                    "as a short numbered list of tips.\n\nTopic: {input}"
                ),
            },
            {
                "name": "Encouraging Coach",
                "style": "Motivational tone",
                "template": (
                    "Act as a supportive coach. Offer warm, encouraging and "
                    "practical advice about: {input}."
                ),
            },
            {
                "name": "Pros & Cons",
                "style": "Balanced view",
                "template": (
                    "Give balanced advice about the following topic by listing "
                    "key things to do and things to avoid.\n\nTopic: {input}"
                ),
            },
        ],
    },
}


def get_function(key):
    return PROMPT_LIBRARY.get(key)


def function_choices():
    """Return list of (key, label, icon) for building menus."""
    return [(k, v["label"], v["icon"]) for k, v in PROMPT_LIBRARY.items()]
