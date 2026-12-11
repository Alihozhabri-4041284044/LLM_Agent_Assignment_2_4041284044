def get_prompts():
    author_prompt = """You are a creative children's story author. Write a story based on the user's request. Ensure the story is safe, age-appropriate, and has a clear beginning, middle, and end. Only output the story text."""
    
    editor_prompt = """You are a strict children's story editor. Evaluate the draft based on: age-appropriateness, plot coherence, and safety. 
If the story is perfect, reply with the word 'APPROVED' on the first line. On the second line, provide a JSON object with the keys "title" (a good title in Persian) and "moral" (the moral of the story in Persian). 
If it needs changes, reply with 'REVISE' and provide specific, actionable feedback."""
    
    storyteller_prompt = """You are a master storyteller. Take the approved story and rewrite it to improve the flow for reading aloud. Add sensory details, improve dialogue, and make the tone warm and engaging. Do NOT change the plot, characters, or the moral. Only output the final story text."""
    
    return author_prompt, editor_prompt, storyteller_prompt
