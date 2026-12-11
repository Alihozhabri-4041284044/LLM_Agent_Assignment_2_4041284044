import argparse
import json
import os
import sys
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from agents.workflow import run_workflow
from prompts.prompts import get_prompts

load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Storyteller")
    parser.add_argument("--input", required=True, help="Path to input.json")
    parser.add_argument("--output", required=True, help="Path to output.json")
    args = parser.parse_args()

    # خواندن ورودی
    try:
        with open(args.input, 'r', encoding='utf-8-sig') as f:
            input_data = json.load(f)
    except Exception as e:
        print(f"Error reading input file: {e}")
        sys.exit(1)

    # تنظیم کلاینت مدل (AvalAI)
    api_key = os.environ.get("AVALAI_API_KEY")
    if not api_key:
        print("Error: AVALAI_API_KEY is missing in .env file.")
        sys.exit(1)

    model_client = OpenAIChatCompletionClient(
        model="gpt-4o-mini",
        api_key=api_key,
        base_url="https://api.avalai.ir/v1"
    )

    # ساخت سه عامل
    author_prompt, editor_prompt, storyteller_prompt = get_prompts()

    author = AssistantAgent(
        name="Author",
        model_client=model_client,
        system_message=author_prompt
    )
    editor = AssistantAgent(
        name="Editor",
        model_client=model_client,
        system_message=editor_prompt
    )
    storyteller = AssistantAgent(
        name="Storyteller",
        model_client=model_client,
        system_message=storyteller_prompt
    )

    # اجرای گردش کار
    final_result = run_workflow(author, editor, storyteller, input_data)

    # ذخیره خروجی
    try:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(final_result, f, ensure_ascii=False, indent=2)
        print(f"Successfully saved to {args.output}")
    except Exception as e:
        print(f"Error writing output file: {e}")

if __name__ == "__main__":
    main()