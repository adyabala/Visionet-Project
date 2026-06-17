import os
import yaml
import json
from dotenv import load_dotenv

load_dotenv()

from groq import Groq
from agents.data_extractor import run_data_extractor
from agents.math_calculator import run_math_calculator
from agents.pdf_generator import run_pdf_generator
from agents.ppt_generator import run_ppt_generator
from agents.excel_generator import run_excel_generator

# Anchor all root-level file reads to the project directory
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(_PROJECT_ROOT, "agent.yaml"), "r") as f:
    config = yaml.safe_load(f)

with open(os.path.join(_PROJECT_ROOT, "master_prompt.md"), "r") as f:
    master_system_prompt = f.read()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

handoff_tool = {
    "type": "function",
    "function": {
        "name": "handoff_to_subagent",
        "description": "Call this to delegate a micro-task to a specialized worker subagent.",
        "parameters": {
            "type": "object",
            "properties": {
                "target_agent": {"type": "string", "enum": config["allowed_subagents"]},
                "task_description": {"type": "string", "description": "Clear instructions for the worker."}
            },
            "required": ["target_agent", "task_description"]
        }
    }
}

def start_agent_engine(user_prompt: str):
    print(f"📥 [User Prompt Input]: {user_prompt}\n" + "="*50)

    messages = [
        {"role": "system", "content": master_system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    loop_count = 0
    final_text_output = ""

    while loop_count < config["orchestrator"]["max_iterations"]:
        loop_count += 1

        response = client.chat.completions.create(
            model=config["orchestrator"]["model"],
            temperature=config["orchestrator"]["temperature"],
            tools=[handoff_tool],
            tool_choice="auto",
            messages=messages
        )

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        if response_message.content:
            print(f"\n🧠 [Orchestrator Brain]:\n{response_message.content}\n")
            final_text_output = response_message.content

        if not tool_calls:
            print("\n🏁 [Master Orchestrator] Workflow Finished. Processing File Generation...")
            break
        else:
            messages.append(response_message)
            latest_extracted_data = ""

            for tool_call in tool_calls:
                tool_input = json.loads(tool_call.function.arguments)
                target = tool_input["target_agent"]
                instructions = tool_input["task_description"]

                print(f"↪️  [Orchestrator] Active Step: Routing to '{target}'...")

                if target == "data_extractor":
                    execution_result = run_data_extractor(instructions)
                    latest_extracted_data = execution_result
                    print(f"🔍 [Debug Data Extractor Raw Output]: {execution_result}")

                elif target == "math_calculator":
                    if latest_extracted_data:
                        extended_instructions = f"{instructions} USING THIS LIVE DATA: {latest_extracted_data}"
                    else:
                        extended_instructions = instructions
                    execution_result = run_math_calculator(extended_instructions)

                print(f"⬅️  [{target}] Execution Complete. Output Context Attached.")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": "handoff_to_subagent",
                    "content": execution_result
                })

    # Final document generation step
    if "### 📊 FINAL EXECUTIVE SUMMARY" in final_text_output:
        print("\n⚙️  [Python Pipeline] Extracting structured data from XML wrapper tags...")
        try:
            raw_json_block = final_text_output.split("<data>")[1].split("</data>")[0].strip()
            print("⚙️  [Python Pipeline] Executing professional visual document builders...")
            pdf_status = run_pdf_generator(raw_json_block)
            ppt_status = run_ppt_generator(raw_json_block)
            excel_status = run_excel_generator(raw_json_block)
            print(f"✅ {pdf_status}")
            print(f"✅ {ppt_status}")
            print(f"   {excel_status}\n")
        except Exception as e:
            print(f"❌ [Python Pipeline Error] Format mismatch: {str(e)}")

if __name__ == "__main__":
    test_query = (
        "Using the fresh report.txt file, perform a full H1 financial analysis for NexaFlow Technologies. "
        "Specifically: "
        "1) Extract total Q1 and Q2 revenue across ALL three divisions (SaaS MRR, Professional Services, Marketplace) and calculate combined Q1 vs Q2 total revenue growth rate. "
        "2) Extract Q1 and Q2 total operating costs (Infrastructure + S&M + R&D + G&A combined) and calculate the cost growth rate. "
        "3) Calculate Q1 and Q2 gross profit (total revenue minus total operating costs) and the profit margin percentage for each quarter. "
        "4) Calculate the MRR growth rate for the SaaS division specifically. "
        "5) Calculate the subscriber growth rate from Q1 to Q2. "
        "Present a complete executive summary with all metrics, a PDF report, PowerPoint deck, and Excel workbook."
    )
    start_agent_engine(test_query)