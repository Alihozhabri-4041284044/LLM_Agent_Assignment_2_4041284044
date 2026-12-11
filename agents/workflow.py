import asyncio
import json
import re
import os
from datetime import datetime

def clean_json_string(text):
    text = text.strip()
    text = re.sub(r'^```json', '', text)
    text = re.sub(r'^```', '', text)
    text = re.sub(r'```$', '', text)
    return text.strip()

async def _run_workflow_async(author, editor, storyteller, input_data):
    child_info = input_data['child']
    story_req = input_data['story_request']
    
    log_data = {"input": input_data, "steps": []}
    
    prompt_author = f"Write a story for a child named {child_info['first_name']}, age {child_info['age']}. Interests: {', '.join(child_info['interests'])}. Theme: {story_req['theme']}. Setting: {story_req['setting']}. Target length: {story_req['target_word_count']} words. Must include: {', '.join(story_req['must_include'])}. Avoid: {', '.join(story_req['avoid'])}."
    
    print("Author is writing the draft...")
    author_response = await author.run(task=prompt_author)
    draft = author_response.messages[-1].content
    log_data["steps"].append({"role": "Author Draft", "content": draft})

    for i in range(2):
        prompt_editor = f"Review this story draft for the target age and requirements. Draft: {draft}\nIf it's good, reply with 'APPROVED' followed by a JSON with title and moral. If it needs fixes, reply with 'REVISE' and your feedback."
        
        print(f"Editor is reviewing (Round {i+1})...")
        editor_response = await editor.run(task=prompt_editor)
        feedback = editor_response.messages[-1].content
        log_data["steps"].append({"role": f"Editor Review {i+1}", "content": feedback})

        if "APPROVED" in feedback:
            print("Editor approved the draft!")
            break
        else:
            print("Editor requested revisions. Author is revising...")
            prompt_revise = f"Revise your story based on this feedback: {feedback}"
            author_response = await author.run(task=prompt_revise)
            draft = author_response.messages[-1].content
            log_data["steps"].append({"role": f"Author Revision {i+1}", "content": draft})

    title = "A Magical Story"
    moral = "Friendship is important."
    try:
        json_str = clean_json_string(feedback)
        start = json_str.find('{')
        end = json_str.rfind('}') + 1
        if start != -1 and end != 0:
            approved_data = json.loads(json_str[start:end])
            title = approved_data.get("title", title)
            moral = approved_data.get("moral", moral)
    except:
        pass

    prompt_storyteller = f"Rewrite this story to make it engaging for reading aloud. Keep the plot exactly the same. Story: {draft}"
    
    print("Storyteller is polishing the story...")
    storyteller_response = await storyteller.run(task=prompt_storyteller)
    final_story = storyteller_response.messages[-1].content
    log_data["steps"].append({"role": "Storyteller Final", "content": final_story})

    os.makedirs("logs", exist_ok=True)
    log_filename = f"logs/{input_data['story_id']}_log.json"
    with open(log_filename, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)

    return {
        "story_id": input_data['story_id'],
        "title": title,
        "story": final_story,
        "moral": moral,
        "age_range": f"{max(1, child_info['age'] - 1)}-{child_info['age'] + 1}"
    }

def run_workflow(author, editor, storyteller, input_data):
    return asyncio.run(_run_workflow_async(author, editor, storyteller, input_data))
