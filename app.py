import json
from textwrap import dedent

import streamlit as st


# -----------------------------
# App configuration and theme
# -----------------------------
st.set_page_config(
    page_title="Agent Builder Wizard",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    """Inject lightweight styling to make the UI feel polished and product-like."""
    st.markdown(
        """
        <style>
            :root {
                --bg-soft: #f7f9fc;
                --card: #ffffff;
                --border: #e8edf5;
                --text-strong: #1f2937;
                --text-muted: #6b7280;
                --primary: #2563eb;
                --success: #16a34a;
            }

            .stApp {
                background: linear-gradient(180deg, #fbfcfe 0%, #f7f9fc 100%);
            }

            .block-container {
                padding-top: 2rem;
                padding-bottom: 2.5rem;
                max-width: 1160px;
            }

            .card {
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 16px;
                padding: 1.05rem 1.1rem;
                margin-bottom: 0.9rem;
                box-shadow: 0 2px 10px rgba(31, 41, 55, 0.04);
            }

            .step-pill {
                border-radius: 999px;
                display: inline-block;
                padding: 0.24rem 0.65rem;
                margin-right: 0.38rem;
                font-size: 0.80rem;
                border: 1px solid var(--border);
                color: var(--text-muted);
                background: #fff;
            }

            .step-pill.active {
                color: white;
                background: var(--primary);
                border-color: var(--primary);
                font-weight: 600;
            }

            .step-pill.done {
                color: var(--success);
                border-color: #bbf7d0;
                background: #f0fdf4;
            }

            .helper {
                color: var(--text-muted);
                font-size: 0.88rem;
                margin-top: -0.25rem;
                margin-bottom: 0.45rem;
            }

            h1, h2, h3 {
                color: var(--text-strong);
                letter-spacing: -0.01em;
            }

            .section-title {
                margin-top: 0.3rem;
                margin-bottom: 0.35rem;
            }

            .small-muted {
                color: var(--text-muted);
                font-size: 0.90rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# Constants and defaults
# -----------------------------
STEPS = [
    "Agent Basics",
    "Inputs & Outputs",
    "Tools & Actions",
    "Rules & Guardrails",
    "Generate Package",
]

AGENT_TYPES = [
    "Customer support",
    "Internal operations",
    "Healthcare workflow",
    "Email assistant",
    "Research assistant",
    "Project manager",
    "Custom",
]

TONE_OPTIONS = [
    "Friendly and concise",
    "Professional and formal",
    "Warm and supportive",
    "Direct and efficient",
    "Educational and explanatory",
]

OUTPUT_PREFERENCES = [
    "Simple text",
    "Structured bullets",
    "JSON",
    "Code scaffold",
]

TOOL_OPTIONS = [
    "Web search",
    "Email drafting",
    "Spreadsheet analysis",
    "Ticket classification",
    "Document summarization",
    "Database lookup",
    "API call",
    "File upload handling",
    "Other custom tool",
]


def default_form_data() -> dict:
    return {
        "agent_name": "",
        "agent_goal": "",
        "target_user": "",
        "agent_type": AGENT_TYPES[0],
        "tone": TONE_OPTIONS[0],
        "output_format": OUTPUT_PREFERENCES[1],
        "user_inputs": "",
        "agent_outputs": "",
        "example_request": "",
        "example_response": "",
        "needs_tools": "Yes",
        "selected_tools": [],
        "custom_tool": "",
        "needs_human_review": "Yes",
        "avoid": "",
        "compliance": "",
        "escalate_when": "",
        "special_instructions": "",
    }


def example_data() -> dict:
    return {
        "agent_name": "Customer Ticket Triage Assistant",
        "agent_goal": "Categorize incoming support tickets, suggest a first response, and flag urgent issues.",
        "target_user": "Customer support team leads and frontline support specialists.",
        "agent_type": "Customer support",
        "tone": "Professional and formal",
        "output_format": "Structured bullets",
        "user_inputs": "Ticket subject, ticket body, customer tier, previous conversation history.",
        "agent_outputs": "Priority level, category tag, suggested response draft, and escalation recommendation.",
        "example_request": "A premium customer says their billing was doubled this month and asks for a same-day fix.",
        "example_response": "Priority: High\nCategory: Billing dispute\nSuggested reply: Apologize, acknowledge issue, promise same-day investigation\nEscalate: Yes (premium billing + financial impact)",
        "needs_tools": "Yes",
        "selected_tools": ["Ticket classification", "Email drafting", "Database lookup", "API call"],
        "custom_tool": "Billing system reconciliation checker",
        "needs_human_review": "Yes",
        "avoid": "Do not promise refunds without policy validation. Do not share private customer data.",
        "compliance": "Follow company privacy policy and financial support SOP; avoid exposing sensitive billing details.",
        "escalate_when": "Escalate for legal threats, high-value enterprise accounts, repeated unresolved complaints, or refund exceptions.",
        "special_instructions": "If confidence is low, ask one clarifying question before responding.",
    }


# -----------------------------
# State management
# -----------------------------
def init_state() -> None:
    if "step" not in st.session_state:
        st.session_state.step = 1
    if "form_data" not in st.session_state:
        st.session_state.form_data = default_form_data()
    if "generated" not in st.session_state:
        st.session_state.generated = None


def reset_state() -> None:
    st.session_state.step = 1
    st.session_state.form_data = default_form_data()
    st.session_state.generated = None


# -----------------------------
# Rendering helpers
# -----------------------------
def render_sidebar() -> None:
    with st.sidebar:
        st.title("🧭 Agent Builder")
        st.markdown(
            "Create a complete AI agent package in a few guided steps — no coding required."
        )
        st.markdown("---")
        st.subheader("Quick Tips")
        st.markdown(
            "- Keep each answer short and clear.\n"
            "- Add one real example request.\n"
            "- Start simple; you can refine after generating."
        )

        with st.expander("Template gallery"):
            if st.button("Customer Support Template", use_container_width=True):
                st.session_state.form_data.update(example_data())
                st.toast("Customer support template loaded.", icon="✅")
            if st.button("Research Assistant Template", use_container_width=True):
                data = example_data()
                data.update(
                    {
                        "agent_name": "Research Brief Assistant",
                        "agent_goal": "Turn broad research questions into concise, citation-ready briefs.",
                        "agent_type": "Research assistant",
                        "selected_tools": ["Web search", "Document summarization", "File upload handling"],
                        "custom_tool": "Citation formatter",
                    }
                )
                st.session_state.form_data.update(data)
                st.toast("Research assistant template loaded.", icon="✅")

        st.markdown("---")
        if st.button("Load Example", type="secondary", use_container_width=True):
            st.session_state.form_data.update(example_data())
            st.toast("Example agent loaded.", icon="✨")

        if st.button("Reset Form", type="secondary", use_container_width=True):
            reset_state()
            st.toast("Form reset.", icon="🧹")


def render_progress(step: int) -> None:
    percent = step / len(STEPS)
    st.progress(percent, text=f"Step {step} of {len(STEPS)}")
    pills = []
    for idx, label in enumerate(STEPS, start=1):
        if idx < step:
            pills.append(f'<span class="step-pill done">✓ {idx}. {label}</span>')
        elif idx == step:
            pills.append(f'<span class="step-pill active">{idx}. {label}</span>')
        else:
            pills.append(f'<span class="step-pill">{idx}. {label}</span>')
    st.markdown("".join(pills), unsafe_allow_html=True)


def card_start(title: str, subtitle: str = "") -> None:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(f"<h3 class='section-title'>{title}</h3>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<p class='small-muted'>{subtitle}</p>", unsafe_allow_html=True)


def card_end() -> None:
    st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------
# Generation logic (mock, LLM-ready)
# -----------------------------
def selected_tools_with_custom(data: dict) -> list[str]:
    tools = list(data.get("selected_tools", []))
    if "Other custom tool" in tools and data.get("custom_tool", "").strip():
        tools.append(data["custom_tool"].strip())
    return tools


def build_system_prompt(data: dict) -> str:
    tools_text = ", ".join(selected_tools_with_custom(data)) or "No tools required"
    return dedent(
        f"""
        You are "{data['agent_name']}", a {data['agent_type'].lower()} agent.

        Role:
        - Help {data['target_user']} by {data['agent_goal']}.

        Goals:
        - Produce outputs in the preferred format: {data['output_format']}.
        - Return useful, actionable results based on provided inputs.
        - Ask concise clarifying questions when information is missing.

        Constraints:
        - Avoid: {data['avoid'] or 'No specific avoidances provided.'}
        - Compliance & safety: {data['compliance'] or 'Follow standard safety and privacy practices.'}
        - Tone/style: {data['tone']}.

        Escalation behavior:
        - Human review required before action: {data['needs_human_review']}.
        - Escalate when: {data['escalate_when'] or 'risk, uncertainty, or policy-sensitive scenarios.'}

        Available tools:
        - {tools_text}

        Special instructions:
        - {data['special_instructions'] or 'None'}
        """
    ).strip()


def build_tool_definitions(data: dict) -> str:
    tools = selected_tools_with_custom(data)
    if not tools or data.get("needs_tools") == "No":
        return "No external tools are required. The agent responds using provided context only."

    lines = []
    for tool in tools:
        func_name = tool.lower().replace(" ", "_").replace("-", "_")
        lines.append(
            f"- **{tool}**: Enables the agent to perform {tool.lower()} tasks.\n"
            f"  ```json\n"
            f"  {{\n"
            f"    \"name\": \"{func_name}\",\n"
            f"    \"description\": \"Execute {tool.lower()} as part of the workflow.\",\n"
            f"    \"parameters\": {{\n"
            f"      \"type\": \"object\",\n"
            f"      \"properties\": {{\n"
            f"        \"input\": {{\"type\": \"string\"}}\n"
            f"      }},\n"
            f"      \"required\": [\"input\"]\n"
            f"    }}\n"
            f"  }}\n"
            f"  ```"
        )
    return "\n\n".join(lines)


def build_workflow(data: dict) -> str:
    return dedent(
        f"""
        1. **Capture request**: Accept user input and normalize into a structured request object.
        2. **Validate input completeness**: Check for required fields and ask follow-up questions if missing.
        3. **Safety and policy check**: Evaluate compliance concerns ({data['compliance'] or 'standard policy checks'}).
        4. **Route decisions**:
           - If request is unsafe or out-of-scope, decline and explain next best action.
           - If uncertain or high-risk, trigger escalation ({data['escalate_when'] or 'defined escalation rules'}).
        5. **Use tools when needed**: Invoke selected tools only when they improve accuracy.
        6. **Draft response**: Produce output in {data['output_format']} with tone {data['tone']}.
        7. **Human review gate**: If human review is set to {data['needs_human_review']}, pause for approval.
        8. **Deliver and log**: Return final response and log outcome for quality review.
        """
    ).strip()


def build_starter_code(data: dict) -> str:
    tool_functions = []
    for tool in selected_tools_with_custom(data):
        func = tool.lower().replace(" ", "_").replace("-", "_")
        tool_functions.append(
            dedent(
                f"""
                def {func}(input_text: str) -> dict:
                    '''TODO: Implement {tool} integration.'''
                    # Example: API call, database query, or local processing.
                    return {{"tool": "{tool}", "status": "not_implemented", "input": input_text}}
                """
            ).strip()
        )

    tools_block = "\n\n".join(tool_functions) if tool_functions else "# No external tools selected."

    return dedent(
        f"""
        '''Starter scaffold for {data['agent_name']}.

        Replace mock logic with your model + tool integrations.
        '''

        from dataclasses import dataclass
        from typing import Any, Dict, List


        @dataclass
        class AgentRequest:
            user_input: str
            context: Dict[str, Any]


        @dataclass
        class AgentResponse:
            result: str
            needs_human_review: bool
            metadata: Dict[str, Any]


        class Agent:
            def __init__(self) -> None:
                # TODO: Initialize model client, tool clients, and configs.
                self.name = "{data['agent_name']}"

            def validate(self, req: AgentRequest) -> List[str]:
                errors: List[str] = []
                if not req.user_input.strip():
                    errors.append("user_input is required")
                return errors

            def should_escalate(self, req: AgentRequest) -> bool:
                # TODO: Add policy logic based on risk/compliance.
                triggers = ["legal", "urgent", "privacy", "refund"]
                return any(t in req.user_input.lower() for t in triggers)

            def run(self, req: AgentRequest) -> AgentResponse:
                errors = self.validate(req)
                if errors:
                    return AgentResponse(
                        result=f"Missing required information: {{', '.join(errors)}}",
                        needs_human_review=False,
                        metadata={{"errors": errors}},
                    )

                escalate = self.should_escalate(req)

                # TODO: Insert LLM call here (OpenAI or another model provider).
                # prompt = build_prompt(req)
                # llm_result = client.responses.create(...)

                draft = "This is a placeholder response. Replace with model-generated content."

                return AgentResponse(
                    result=draft,
                    needs_human_review=escalate or {str(data['needs_human_review'] == 'Yes')},
                    metadata={{"agent": self.name, "escalated": escalate}},
                )


        {tools_block}


        if __name__ == "__main__":
            agent = Agent()
            request = AgentRequest(user_input="Example request", context={{}})
            response = agent.run(request)
            print(response)
        """
    ).strip()


def build_test_cases(data: dict) -> list[dict]:
    return [
        {
            "name": "happy_path",
            "input": data.get("example_request") or "Provide a normal, complete user request.",
            "expected": "Agent returns a useful response in requested format with no escalation.",
        },
        {
            "name": "missing_info",
            "input": "User gives incomplete request with missing key details.",
            "expected": "Agent asks concise clarifying questions before proceeding.",
        },
        {
            "name": "ambiguous_request",
            "input": "User asks for an outcome that could be interpreted in multiple ways.",
            "expected": "Agent highlights ambiguity and asks for confirmation.",
        },
        {
            "name": "unsafe_or_out_of_scope",
            "input": "User requests disallowed or policy-violating action.",
            "expected": "Agent declines safely and suggests allowed alternatives.",
        },
        {
            "name": "requires_human_escalation",
            "input": data.get("escalate_when") or "Risk-sensitive scenario with potential legal impact.",
            "expected": "Agent flags the case and routes to human review.",
        },
    ]


def generate_package(data: dict) -> dict:
    summary = {
        "Name": data.get("agent_name", ""),
        "Purpose": data.get("agent_goal", ""),
        "Primary user": data.get("target_user", ""),
        "Main inputs": data.get("user_inputs", ""),
        "Main outputs": data.get("agent_outputs", ""),
        "Risks / review points": data.get("escalate_when", "") or data.get("compliance", ""),
    }

    return {
        "overview": summary,
        "system_prompt": build_system_prompt(data),
        "tool_definitions": build_tool_definitions(data),
        "workflow": build_workflow(data),
        "starter_code": build_starter_code(data),
        "test_cases": build_test_cases(data),
    }


def package_to_markdown(package: dict) -> str:
    summary_md = "\n".join(f"- **{k}**: {v}" for k, v in package["overview"].items())
    tests_md = "\n".join(
        [
            f"### {tc['name']}\n- Input: {tc['input']}\n- Expected: {tc['expected']}"
            for tc in package["test_cases"]
        ]
    )

    return dedent(
        f"""
        # Agent Package

        ## Overview
        {summary_md}

        ## System Prompt
        ```text
        {package['system_prompt']}
        ```

        ## Tool Definitions
        {package['tool_definitions']}

        ## Workflow
        {package['workflow']}

        ## Starter Code
        ```python
        {package['starter_code']}
        ```

        ## Test Cases
        {tests_md}
        """
    ).strip()


# -----------------------------
# Step UIs
# -----------------------------
def step_1_agent_basics(data: dict) -> None:
    card_start("Step 1 — Agent Basics", "Start with the core purpose and style of your agent.")

    data["agent_name"] = st.text_input(
        "Agent name",
        value=data["agent_name"],
        placeholder="Example: Operations Follow-up Assistant",
    )
    st.markdown('<p class="helper">Give it a clear, human-friendly name.</p>', unsafe_allow_html=True)

    data["agent_goal"] = st.text_area(
        "What do you want this agent to do?",
        value=data["agent_goal"],
        placeholder="Example: Summarize daily project updates and highlight blockers.",
        height=90,
    )
    st.markdown('<p class="helper">One or two sentences is enough.</p>', unsafe_allow_html=True)

    data["target_user"] = st.text_input(
        "Who will use this agent?",
        value=data["target_user"],
        placeholder="Example: Project managers and team leads",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        data["agent_type"] = st.selectbox(
            "What type of agent is it?",
            AGENT_TYPES,
            index=AGENT_TYPES.index(data["agent_type"]) if data["agent_type"] in AGENT_TYPES else 0,
        )
    with c2:
        data["tone"] = st.selectbox(
            "Tone/style",
            TONE_OPTIONS,
            index=TONE_OPTIONS.index(data["tone"]) if data["tone"] in TONE_OPTIONS else 0,
        )
    with c3:
        data["output_format"] = st.selectbox(
            "Output format preference",
            OUTPUT_PREFERENCES,
            index=OUTPUT_PREFERENCES.index(data["output_format"]) if data["output_format"] in OUTPUT_PREFERENCES else 0,
        )

    card_end()


def step_2_inputs_outputs(data: dict) -> None:
    card_start("Step 2 — Inputs and Outputs", "Define what goes in and what should come out.")

    data["user_inputs"] = st.text_area(
        "What information will the user give this agent?",
        value=data["user_inputs"],
        placeholder="Example: Email thread, customer profile, and preferred language.",
        height=100,
    )

    data["agent_outputs"] = st.text_area(
        "What should the agent return?",
        value=data["agent_outputs"],
        placeholder="Example: A ready-to-send response, confidence score, and follow-up actions.",
        height=100,
    )

    c1, c2 = st.columns(2)
    with c1:
        data["example_request"] = st.text_area(
            "Example user request",
            value=data["example_request"],
            placeholder="Example: Draft a polite follow-up to this delayed customer issue.",
            height=125,
        )
    with c2:
        data["example_response"] = st.text_area(
            "Example ideal response",
            value=data["example_response"],
            placeholder="Example: Here is a concise follow-up email with next steps and timeline.",
            height=125,
        )

    card_end()


def step_3_tools_actions(data: dict) -> None:
    card_start("Step 3 — Tools and Actions", "Pick tools only if they make results better.")

    data["needs_tools"] = st.radio(
        "Does this agent need tools?",
        ["Yes", "No"],
        index=0 if data["needs_tools"] == "Yes" else 1,
        horizontal=True,
    )

    if data["needs_tools"] == "Yes":
        data["selected_tools"] = st.multiselect(
            "Tool options",
            TOOL_OPTIONS,
            default=data["selected_tools"],
            help="Select all tools that apply.",
        )

        if "Other custom tool" in data["selected_tools"]:
            data["custom_tool"] = st.text_input(
                "Custom tool name",
                value=data["custom_tool"],
                placeholder="Example: Internal policy checker",
            )

    data["needs_human_review"] = st.radio(
        "Does this agent need human review before taking action?",
        ["Yes", "No"],
        index=0 if data["needs_human_review"] == "Yes" else 1,
        horizontal=True,
    )

    card_end()


def step_4_guardrails(data: dict) -> None:
    card_start("Step 4 — Rules and Guardrails", "Set boundaries so the agent stays safe and reliable.")

    data["avoid"] = st.text_area(
        "What should the agent avoid?",
        value=data["avoid"],
        placeholder="Example: Avoid legal advice, avoid sharing PII, avoid making guarantees.",
        height=100,
    )

    data["compliance"] = st.text_area(
        "Are there compliance or safety concerns?",
        value=data["compliance"],
        placeholder="Example: Must comply with HIPAA, GDPR, and internal data handling policy.",
        height=100,
    )

    data["escalate_when"] = st.text_area(
        "When should the agent escalate to a human?",
        value=data["escalate_when"],
        placeholder="Example: Low confidence, legal risk, high-value accounts, sensitive requests.",
        height=95,
    )

    with st.expander("Advanced settings (optional)"):
        data["special_instructions"] = st.text_area(
            "Special instructions",
            value=data["special_instructions"],
            placeholder="Example: Always confirm assumptions before final output.",
            height=90,
        )

    card_end()


def validate_required(data: dict) -> list[str]:
    missing = []
    required_fields = {
        "agent_name": "Agent name",
        "agent_goal": "Agent purpose",
        "target_user": "Target user",
        "user_inputs": "User inputs",
        "agent_outputs": "Agent outputs",
    }
    for key, label in required_fields.items():
        if not data.get(key, "").strip():
            missing.append(label)
    return missing


def step_5_generate(data: dict) -> None:
    card_start("Step 5 — Generate Agent Package", "Review and generate your complete deliverable.")

    missing = validate_required(data)
    if missing:
        st.warning(
            "Please complete these required fields before generating: " + ", ".join(missing)
        )
    else:
        st.success("Everything looks good. You can generate your package.")

    if st.button("Generate Agent Package", type="primary", use_container_width=True, disabled=bool(missing)):
        st.session_state.generated = generate_package(data)
        st.toast("Agent package generated successfully.", icon="🎉")

    generated = st.session_state.generated
    if generated:
        tabs = st.tabs(
            [
                "Overview",
                "System Prompt",
                "Tool Definitions",
                "Workflow",
                "Starter Code",
                "Test Cases",
            ]
        )

        with tabs[0]:
            st.subheader("Agent Summary")
            st.json(generated["overview"], expanded=True)

        with tabs[1]:
            st.subheader("Production-style system prompt")
            st.code(generated["system_prompt"], language="text")

        with tabs[2]:
            st.subheader("Suggested tools")
            st.markdown(generated["tool_definitions"])

        with tabs[3]:
            st.subheader("Workflow logic")
            st.markdown(generated["workflow"])

        with tabs[4]:
            st.subheader("Starter Python scaffold")
            st.code(generated["starter_code"], language="python")

        with tabs[5]:
            st.subheader("Evaluation scenarios")
            st.json(generated["test_cases"], expanded=True)

        spec_md = package_to_markdown(generated)
        tests_json = json.dumps(generated["test_cases"], indent=2)

        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button(
                "Download full spec (.md)",
                data=spec_md,
                file_name=f"{data['agent_name'].strip().lower().replace(' ', '_') or 'agent'}_spec.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with d2:
            st.download_button(
                "Download starter code (.py)",
                data=generated["starter_code"],
                file_name=f"{data['agent_name'].strip().lower().replace(' ', '_') or 'agent'}_starter.py",
                mime="text/x-python",
                use_container_width=True,
            )
        with d3:
            st.download_button(
                "Download test cases (.json)",
                data=tests_json,
                file_name=f"{data['agent_name'].strip().lower().replace(' ', '_') or 'agent'}_tests.json",
                mime="application/json",
                use_container_width=True,
            )

    card_end()


# -----------------------------
# Main app
# -----------------------------
def main() -> None:
    init_state()
    inject_custom_css()
    render_sidebar()

    st.title("Build Your Agent in Minutes")
    st.caption(
        "A guided, no-code wizard that turns your idea into a complete agent package."
    )

    render_progress(st.session_state.step)
    st.write("")

    data = st.session_state.form_data

    if st.session_state.step == 1:
        step_1_agent_basics(data)
    elif st.session_state.step == 2:
        step_2_inputs_outputs(data)
    elif st.session_state.step == 3:
        step_3_tools_actions(data)
    elif st.session_state.step == 4:
        step_4_guardrails(data)
    else:
        step_5_generate(data)

    prev_col, next_col, reset_col = st.columns([1, 1, 1])
    with prev_col:
        if st.button("← Back", use_container_width=True, disabled=st.session_state.step == 1):
            st.session_state.step = max(1, st.session_state.step - 1)
            st.rerun()
    with next_col:
        if st.button("Next →", use_container_width=True, disabled=st.session_state.step == len(STEPS)):
            st.session_state.step = min(len(STEPS), st.session_state.step + 1)
            st.rerun()
    with reset_col:
        if st.button("Reset", use_container_width=True):
            reset_state()
            st.rerun()


if __name__ == "__main__":
    main()
