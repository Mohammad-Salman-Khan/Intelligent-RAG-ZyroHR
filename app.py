import logging
import uuid
from datetime import datetime
from html import escape

import streamlit as st


LOGGER = logging.getLogger(__name__)
SUGGESTIONS = (
    ("Leave & time off", "How does Earned Leave accrue every month?", "calendar_month"),
    ("Health benefits", "What medical insurance coverage is provided?", "health_and_safety"),
    ("Notice period", "What is the notice period for employees?", "description"),
    ("Flexible work", "What are the Work From Home eligibility rules?", "home_work"),
    ("Parental leave", "What is the maternity leave entitlement?", "family_restroom"),
    ("Security", "What are the password security requirements?", "lock"),
    ("Business travel", "What is the international travel allowance?", "flight"),
    ("Workplace conduct", "How do I raise a POSH complaint?", "gavel"),
)
STARTER_COUNT = 4
MARKDOWN_ESCAPES = {ord(character): "\\" + character for character in "\\`*_[]~!:"}

APP_CSS = """
<style>
/* Palette */
.stApp {
    --canvas: #faf7f0;
    --rail: #f2eee5;
    --surface: #fffdfa;
    --hover: #f4f6ed;
    --user-surface: #ecefe4;
    --ink: #252923;
    --muted: #64675d;
    --line: #e1dbce;
    --accent: #3c5647;
    --accent-soft: #e5ebdf;
    --on-accent: #fffdfa;
    --focus: #587762;
    --shadow: 0 2px 5px #2b231408;
    --composer-shadow: 0 4px 18px #2b23140d;
    --reading-width: 48rem;
    --gutter: clamp(1rem, 4vw, 3rem);
    --sans: "Inter", "Segoe UI", system-ui, sans-serif;
    --serif: "Georgia", "Times New Roman", serif;
    color-scheme: light;
    color: var(--ink);
    background: var(--canvas);
}
.stApp :is([data-testid="stMain"], [data-testid="stSidebar"]) {
    color: var(--ink);
    font-family: var(--sans);
}
.stApp :is(button, textarea, [data-testid="stMarkdownContainer"], [data-testid="stText"]) {
    font-family: var(--sans);
}
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stText"] {
    color: var(--ink);
}
.stApp :is([data-testid="stMain"], [data-testid="stHeader"]) {
    background: var(--canvas);
}
[data-testid="stDecoration"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"] {
    display: none;
}
.stApp [data-testid="stExpandSidebarButton"],
.stApp [data-testid="stSidebarCollapseButton"] button,
.stApp :is([data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"])
    [data-testid="stIconMaterial"] {
    color: var(--muted);
}
.stApp [data-testid="stExpandSidebarButton"] {
    background: var(--rail);
    border: 1px solid var(--line);
    border-radius: 0.6rem;
}
.stApp [data-testid="stSidebarCollapseButton"] {
    opacity: 1;
    visibility: visible;
}
.stApp button:focus-visible,
.stApp summary:focus-visible {
    outline: 2px solid var(--focus);
    outline-offset: 2px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--rail);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebarUserContent"] {
    padding: 0.15rem 1.15rem 1.4rem;
}
.brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.2rem 0.15rem 0.85rem;
}
.brand-mark {
    display: grid;
    place-items: center;
    flex: none;
    width: 2.35rem;
    height: 2.35rem;
    border-radius: 0.75rem;
    background: var(--accent);
    color: var(--on-accent);
    font-size: 1.3rem;
    line-height: 1;
}
.brand-name {
    color: var(--ink);
    font: 700 1.4rem/1.05 var(--serif);
    letter-spacing: -0.035em;
}
.brand-description {
    margin-top: 0.24rem;
    color: var(--muted);
    font-size: 0.75rem;
}
.st-key-sidebar_actions,
.st-key-chat_history,
.st-key-sidebar_details {
    gap: 0.35rem;
}
.stApp :is(.stButton, [data-testid="stPopover"]) button {
    background: var(--surface);
    border: 1px solid var(--line);
    color: var(--ink);
    border-radius: 0.75rem;
    box-shadow: none;
    transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease;
}
.stApp :is(.stButton, [data-testid="stPopover"]) button:hover {
    background: var(--hover);
    border-color: var(--focus);
    color: var(--accent);
}
.stApp button [data-testid="stMarkdownContainer"] {
    color: inherit;
}
.stApp :is(.st-key-starter_questions, [data-testid="stSidebar"]) .stButton button > div {
    width: 100%;
    justify-content: flex-start;
}
[data-testid="stSidebar"] :is(.stButton, [data-testid="stPopover"]) button {
    min-height: 2.55rem;
    justify-content: flex-start;
    text-align: left;
    padding-inline: 0.6rem;
}
[data-testid="stSidebar"] button p {
    font-size: 0.875rem;
}
.stApp .st-key-new_chat button,
.stApp .st-key-new_chat button:hover {
    min-height: 2.75rem;
    background: var(--accent);
    border-color: var(--accent);
    color: var(--on-accent);
}
.stApp .st-key-new_chat button:hover {
    filter: brightness(1.1);
}
.stApp :is(.st-key-chat_history, .st-key-sidebar_actions, .st-key-sidebar_details)
    button:not([data-testid="stBaseButton-primary"]) {
    background: transparent;
    border-color: transparent;
}
.stApp :is(.st-key-chat_history, .st-key-sidebar_actions, .st-key-sidebar_details)
    button:not([data-testid="stBaseButton-primary"]):hover {
    background: var(--hover);
    border-color: var(--line);
}
.stApp .st-key-chat_history [data-testid="stBaseButton-primary"] {
    background: var(--accent-soft);
    border-color: var(--accent-soft);
    color: var(--ink);
}
.st-key-chat_history button [data-testid="stMarkdownContainer"] {
    min-width: 0;
}
.st-key-chat_history button [data-has-shortcut] {
    min-width: 0;
    justify-content: flex-start;
}
.st-key-chat_history button [data-has-shortcut] > span:first-child {
    flex: none;
}
.st-key-chat_history button p {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.sidebar-heading {
    margin: 0.8rem 0 0.15rem;
    padding: 0.7rem 0.55rem 0.1rem;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-size: 0.75rem;
    font-weight: 650;
}
.stApp [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {
    padding: 0.35rem 0.6rem 0.55rem;
}
.st-key-dark_mode label > div:first-of-type {
    border: 1px solid var(--line);
    background: var(--line);
}
.st-key-dark_mode label:has(input:checked) > div:first-of-type {
    background: var(--focus);
}
.stApp [data-testid="stCaptionContainer"] p {
    color: var(--muted);
}
.stApp [data-testid="stPopoverBody"] {
    background: var(--surface);
    border-color: var(--line);
    color: var(--ink);
}
.stApp [data-testid="stPopoverBody"] button {
    text-align: left;
    justify-content: flex-start;
}

/* Welcome and conversation */
[data-testid="stMainBlockContainer"] {
    padding: 4.15rem var(--gutter) 1.5rem;
}
.st-key-conversation {
    width: min(100%, var(--reading-width));
    margin-inline: auto;
}
.welcome {
    margin: clamp(1.5rem, 6vh, 5rem) auto 1.4rem;
    text-align: center;
}
.welcome .brand-mark {
    width: 3.2rem;
    height: 3.2rem;
    margin: 0 auto 1.05rem;
    border-radius: 1rem;
    background: var(--accent-soft);
    color: var(--accent);
    font-size: 1.75rem;
}
.welcome h1 {
    padding: 0;
    margin: 0;
    color: var(--ink);
    font: 400 clamp(2.35rem, 5.6vw, 3.9rem)/1.08 var(--serif);
    letter-spacing: -0.058em;
}
.welcome p {
    margin: 0.75rem auto 0;
    max-width: 31rem;
    color: var(--muted);
    font-size: 1rem;
    line-height: 1.55;
}
.st-key-starter_questions {
    width: min(100%, 40rem);
    margin-inline: auto;
    gap: 0.7rem;
}
.st-key-starter_questions [data-testid="stHorizontalBlock"] {
    gap: 0.7rem;
}
.stApp .st-key-starter_questions button {
    justify-content: flex-start;
    align-items: center;
    text-align: left;
    gap: 0.8rem;
    min-height: 5.25rem;
    padding: 0.75rem 0.85rem;
    box-shadow: var(--shadow);
}
.st-key-starter_questions button [data-testid="stIconMaterial"] {
    flex: none;
    width: 2rem;
    height: 2rem;
    background: var(--accent-soft);
    border-radius: 0.6rem;
    color: var(--accent);
    font-size: 1.05rem;
}
.st-key-starter_questions button [data-has-shortcut] {
    justify-content: flex-start;
    gap: 0.65rem;
    min-width: 0;
}
.st-key-starter_questions button [data-has-shortcut] > span:first-child {
    flex: 0 0 2rem;
}
.st-key-starter_questions button p {
    color: var(--muted);
    font-size: 0.82rem;
    line-height: 1.35;
}
.st-key-starter_questions button strong {
    display: block;
    margin-bottom: 0.18rem;
    color: var(--ink);
    font-size: 0.9rem;
}
.st-key-more_questions {
    margin-inline: auto;
}
.stApp .st-key-more_questions button {
    background: transparent;
    border-color: transparent;
    color: var(--accent);
    min-height: 2.5rem;
}
.stApp .st-key-more_questions button:hover {
    background: var(--hover);
}
.st-key-conversation_header {
    border-bottom: 1px solid var(--line);
    padding-bottom: 0.7rem;
}
.st-key-conversation_header > [data-testid="stElementContainer"]:has(.conversation-title) {
    flex: 1 1 0;
    min-width: min(16rem, 100%);
}
.conversation-title {
    margin: 0;
    padding: 0;
    color: var(--ink);
    font: 400 clamp(1.45rem, 3vw, 1.8rem)/1.2 var(--serif);
    letter-spacing: -0.025em;
    overflow-wrap: anywhere;
}
.stApp [data-testid="stChatMessage"] {
    border: 1px solid var(--line);
    border-radius: 1rem;
    padding: 1rem;
    gap: 0.85rem;
    background: var(--surface);
    box-shadow: var(--shadow);
}
.stApp [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    width: fit-content;
    max-width: 88%;
    min-width: 0;
    margin-left: auto;
    flex-direction: row-reverse;
    background: var(--user-surface);
}
[data-testid="stChatMessageContent"] {
    min-width: 0;
    overflow-wrap: anywhere;
}
[data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] :is(p, li) {
    line-height: 1.65;
}
[data-testid="stChatMessageAvatarUser"] + [data-testid="stChatMessageContent"] p {
    white-space: pre-line;
}
[data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] a {
    color: var(--accent);
}
[data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] :is(th, td) {
    border-color: var(--line);
}
[data-testid="stChatMessageContent"] [data-testid="stMarkdownContainer"] th {
    background: var(--accent-soft);
}
.stApp [data-testid="stChatMessageAvatarUser"],
.stApp [data-testid="stChatMessageAvatarAssistant"] {
    background: var(--accent-soft);
    border-radius: 0.6rem;
    color: var(--accent);
}
.stApp [data-testid="stExpander"] details {
    border-color: var(--line);
    border-radius: 0.65rem;
}
.stApp [data-testid="stExpander"] summary {
    color: var(--muted);
}
.stApp [data-testid="stExpander"] summary:hover {
    color: var(--accent);
}

/* Pinned composer */
.stApp [data-testid="stBottom"],
.stApp [data-testid="stBottom"] > div {
    background: var(--canvas);
}
.stApp [data-testid="stBottomBlockContainer"] {
    width: min(100%, calc(var(--reading-width) + 2 * var(--gutter)));
    padding: 0.65rem var(--gutter) max(0.8rem, env(safe-area-inset-bottom));
}
.st-key-composer {
    gap: 0.4rem;
}
.stApp [data-testid="stChatInput"] > div {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 1.15rem;
    box-shadow: var(--composer-shadow);
}
.stApp [data-testid="stChatInput"] > div:focus-within {
    border-color: var(--focus);
    box-shadow: 0 0 0 2px var(--accent-soft);
}
.stApp [data-testid="stChatInput"] textarea {
    color: var(--ink);
    font-size: 1rem;
}
.stApp [data-testid="stChatInput"] textarea::placeholder {
    color: var(--muted);
}
.stApp [data-testid="stChatInputSubmitButton"] {
    background: var(--accent);
    color: var(--on-accent);
    border-radius: 0.7rem;
}
.stApp [data-testid="stChatInputSubmitButton"]:hover:not(:disabled) {
    background: var(--focus);
    color: var(--on-accent);
}
.stApp [data-testid="stChatInputSubmitButton"]:disabled {
    background: var(--accent-soft);
    color: var(--muted);
}
.composer-note {
    margin: 0;
    text-align: center;
    color: var(--muted);
    font-size: 0.72rem;
    line-height: 1.4;
}

@media (max-width: 640px) {
    .welcome {
        margin-top: 0.6rem;
        margin-bottom: 0.55rem;
    }
    .welcome .brand-mark {
        width: 2.6rem;
        height: 2.6rem;
        margin-bottom: 0.75rem;
    }
    .st-key-starter_questions {
        gap: 0.5rem;
    }
    .st-key-starter_questions [data-testid="stHorizontalBlock"] {
        flex-direction: column;
        align-items: stretch;
        gap: 0.5rem;
    }
    .st-key-starter_questions [data-testid="stColumn"] {
        width: 100%;
        flex: 1 1 auto;
    }
    .stApp .st-key-starter_questions button {
        min-height: 3.45rem;
        padding-block: 0.55rem;
    }
    .stApp [data-testid="stChatMessage"] {
        padding: 0.75rem;
        gap: 0.6rem;
    }
    .stApp [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        max-width: 96%;
    }
}
@media (prefers-reduced-motion: reduce) {
    .stApp :is(.stButton, [data-testid="stPopover"]) button {
        transition: none;
    }
}
</style>
"""

DARK_PALETTE = """
<style>
.stApp {
    --canvas: #20231f;
    --rail: #252823;
    --surface: #2b2f28;
    --hover: #353d32;
    --user-surface: #333d32;
    --ink: #f2efe7;
    --muted: #bec4b7;
    --line: #444b40;
    --accent: #bfd4bd;
    --accent-soft: #3b4c3e;
    --on-accent: #202c23;
    --focus: #a5c6a4;
    --shadow: 0 2px 5px #0002;
    --composer-shadow: 0 4px 18px #0003;
    color-scheme: dark;
}
</style>
"""


def create_chat():
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {
        "title": "New chat",
        "messages": [],
        "created": datetime.now().strftime("%d %b, %I:%M %p"),
    }
    open_chat(chat_id)


def open_chat(chat_id):
    st.session_state.active_chat = chat_id
    st.session_state.pending_question = None


def clear_current_chat():
    chat = st.session_state.chats[st.session_state.active_chat]
    chat.update(title="New chat", messages=[])
    st.session_state.pending_question = None


def initialize_state():
    state = st.session_state
    state.setdefault("chats", {})
    state.setdefault("pending_question", None)
    state.setdefault("show_suggestions", False)
    state.setdefault("dark_mode", False)
    if state.get("active_chat") not in state.chats:
        create_chat()


def queue_question(question):
    st.session_state.pending_question = question
    for key in ("sidebar_questions", "conversation_questions"):
        if key in st.session_state:
            st.session_state[key] = False


def toggle_suggestions():
    st.session_state.show_suggestions = not st.session_state.show_suggestions


def render_question_menu(label, key, *, width="content"):
    with st.popover(label, icon=":material/forum:", key=key, on_change="rerun", width=width):
        for index, (_, question, _) in enumerate(SUGGESTIONS):
            st.button(
                question,
                key=f"{key}_{index}",
                width="stretch",
                on_click=queue_question,
                args=(question,),
            )


def render_sidebar():
    with st.sidebar:
        st.html(
            '<div class="brand"><span class="brand-mark" aria-hidden="true">✦</span>'
            '<div><div class="brand-name">ZyroHR</div>'
            '<div class="brand-description">HR policy assistant</div></div></div>'
        )
        with st.container(key="sidebar_actions"):
            st.button(
                "New chat",
                key="new_chat",
                icon=":material/add:",
                type="primary",
                width="stretch",
                on_click=create_chat,
            )
            render_question_menu("Explore HR questions", "sidebar_questions", width="stretch")

        with st.container(key="chat_history"):
            st.html('<h2 class="sidebar-heading">Recent conversations</h2>')
            for chat_id, chat in reversed(list(st.session_state.chats.items())):
                title = " ".join(chat["title"].split()) or "New chat"
                st.button(
                    title.translate(MARKDOWN_ESCAPES),
                    key=f"history_{chat_id}",
                    icon=":material/chat_bubble:",
                    type="primary" if chat_id == st.session_state.active_chat else "secondary",
                    help=title,
                    width="stretch",
                    on_click=open_chat,
                    args=(chat_id,),
                )

        with st.container(key="sidebar_details"):
            with st.expander("Settings", icon=":material/settings:"):
                st.toggle("Dark appearance", key="dark_mode")
                st.button(
                    "Clear current chat",
                    icon=":material/delete:",
                    width="stretch",
                    on_click=clear_current_chat,
                )
            with st.expander("About", icon=":material/info:"):
                st.caption("ZyroHR answers questions using the Zyro Dynamics HR policy library.")
                st.caption("ZyroHR v1.0 · Powered by Groq, FAISS, and Sentence Transformers")


def render_welcome():
    st.html(
        '<section class="welcome" aria-labelledby="welcome-title">'
        '<div class="brand-mark" aria-hidden="true">✦</div>'
        '<h1 id="welcome-title">How can I help?</h1>'
        '<p>Ask about leave, benefits, and workplace policies at Zyro Dynamics.</p>'
        '</section>'
    )
    expanded = st.session_state.show_suggestions
    visible = SUGGESTIONS if expanded else SUGGESTIONS[:STARTER_COUNT]
    with st.container(key="starter_questions"):
        for start in range(0, len(visible), 2):
            columns = st.columns(2, gap="small")
            for index, (column, (topic, question, icon)) in enumerate(
                zip(columns, visible[start:start + 2]), start=start
            ):
                column.button(
                    f"**{topic}** {question}",
                    key=f"suggestion_{index}",
                    icon=f":material/{icon}:",
                    width="stretch",
                    wrap=True,
                    on_click=queue_question,
                    args=(question,),
                )
    st.button(
        "Show fewer questions" if expanded else "More questions",
        key="more_questions",
        icon=":material/expand_less:" if expanded else ":material/expand_more:",
        icon_position="right",
        on_click=toggle_suggestions,
    )


def render_conversation_header(title):
    with st.container(
        key="conversation_header", horizontal=True, horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        st.html(f'<h1 class="conversation-title">{escape(title)}</h1>', width="content")
        render_question_menu("Suggested questions", "conversation_questions")


def render_message_content(message):
    if message.get("error"):
        st.error(message["content"], icon=":material/info:")
    else:
        st.markdown(message["content"])

    if message.get("sources"):
        with st.expander("View source documents", icon=":material/description:"):
            for source in message["sources"]:
                st.text(source)


def get_assistant_message(question):
    try:
        # Initialize the policy index while the first question is loading.
        from rag_pipeline import ask_bot

        result = ask_bot(question)
        return {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
    except Exception as error:
        LOGGER.warning("ZyroHR response failed (%s)", type(error).__name__)
        return {
            "role": "assistant",
            "content": "I couldn’t get a response. Please try asking again.",
            "error": True,
        }


def render_composer():
    with st.bottom:
        with st.container(key="composer"):
            question = st.chat_input("Ask anything...", key="chat_input", submit_mode="disable")
            st.html(
                '<p class="composer-note">AI can make mistakes. Verify important information.</p>'
            )
    return question


def main():
    st.set_page_config(
        page_title="ZyroHR | AI Assistant",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="auto",
    )
    initialize_state()
    st.html(APP_CSS + (DARK_PALETTE if st.session_state.dark_mode else ""))

    typed_question = render_composer()
    question = (st.session_state.pending_question or typed_question or "").strip()
    st.session_state.pending_question = None
    chat = st.session_state.chats[st.session_state.active_chat]
    messages = chat["messages"]

    if question:
        st.session_state.show_suggestions = False
        if not messages:
            title = " ".join(question.split())
            chat["title"] = title if len(title) <= 64 else f"{title[:63].rstrip()}…"
        messages.append({"role": "user", "content": question})

    render_sidebar()
    with st.container(key="conversation"):
        if messages:
            render_conversation_header(chat["title"])
            for message in messages:
                with st.chat_message(message["role"]):
                    render_message_content(message)
        else:
            render_welcome()

        if question:
            with st.chat_message("assistant"):
                with st.spinner("Searching company HR policies…"):
                    response = get_assistant_message(question)
                    messages.append(response)
                render_message_content(response)


if __name__ == "__main__":
    main()
