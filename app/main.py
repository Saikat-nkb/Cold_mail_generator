import streamlit as st
from langchain_community.document_loaders import WebBaseLoader
import time
from chains import Chain
from portfolio import Portfolio
from utils import clean_text

def load_css():
    st.markdown("""
        <style>
        :root {
            color-scheme: light;
            --ink: #17251f;
            --muted: #68766f;
            --line: #e2e8e2;
            --paper: #f5f7f2;
            --green: #245c43;
            --lime: #d7f58a;
        }

        .stApp {
            background:
                radial-gradient(ellipse at 86% 7%, rgba(215, 245, 138, .22), transparent 30rem),
                var(--paper);
            color: var(--ink);
        }

        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stAppViewContainer"] > .main .block-container {
            max-width: 1160px;
            padding: 1.5rem 2rem 4rem;
        }
        #MainMenu, footer { visibility: hidden; }

        .topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: .5rem 0 2.5rem;
        }
        .brand {
            display: flex;
            align-items: center;
            gap: .7rem;
            color: var(--ink);
            font-size: 1.05rem;
            font-weight: 750;
            letter-spacing: -.04em;
        }
        .brand-mark {
            display: grid;
            width: 2.25rem;
            height: 2.25rem;
            place-items: center;
            border-radius: .75rem;
            background: var(--green);
            color: var(--lime);
            font-size: 1.1rem;
            font-weight: 800;
        }
        .topbar-note {
            color: var(--muted);
            font-size: .75rem;
            font-weight: 650;
            letter-spacing: .09em;
            text-transform: uppercase;
        }

        .eyebrow {
            display: inline-flex;
            align-items: center;
            gap: .5rem;
            margin-bottom: 1rem;
            color: var(--green);
            font-size: .72rem;
            font-weight: 750;
            letter-spacing: .11em;
            text-transform: uppercase;
        }
        .eyebrow-dot {
            width: .45rem;
            height: .45rem;
            border-radius: 50%;
            background: #8dbd43;
        }
        .hero-title {
            max-width: 700px;
            margin: 0;
            color: var(--ink);
            font-size: clamp(2.7rem, 5vw, 4.65rem);
            font-weight: 760;
            letter-spacing: -.075em;
            line-height: .99;
        }
        .hero-title span { color: var(--green); }
        .hero-copy {
            max-width: 560px;
            margin: 1.25rem 0 0;
            color: var(--muted);
            font-size: 1.05rem;
            line-height: 1.7;
        }
        .hero-note {
            display: flex;
            align-items: center;
            gap: .55rem;
            margin-top: 1.5rem;
            color: #53665b;
            font-size: .82rem;
            font-weight: 600;
        }
        .hero-note-mark { color: var(--green); font-weight: 800; }

        .preview-card {
            position: relative;
            margin: .25rem 0 0 1rem;
            padding: 1.25rem;
            border: 1px solid rgba(226, 232, 226, .9);
            border-radius: 1.25rem;
            background: rgba(255, 255, 255, .86);
            box-shadow: 0 24px 70px rgba(32, 54, 41, .09);
            transform: rotate(1deg);
        }
        .preview-head, .preview-foot {
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .preview-head {
            padding-bottom: 1rem;
            color: var(--muted);
            font-size: .65rem;
            font-weight: 750;
            letter-spacing: .1em;
        }
        .preview-badge {
            padding: .3rem .55rem;
            border-radius: 99px;
            background: #eff6e2;
            color: var(--green);
            letter-spacing: .04em;
        }
        .preview-subject {
            margin: .25rem 0 .85rem;
            color: var(--ink);
            font-size: .88rem;
            font-weight: 700;
        }
        .preview-rule { height: 1px; background: var(--line); }
        .preview-body {
            padding: .75rem 0 1rem;
            color: #59665f;
            font-size: .77rem;
            line-height: 1.65;
        }
        .preview-body p { margin: .45rem 0; }
        .preview-signature { color: var(--ink); font-weight: 650; }
        .preview-foot {
            padding-top: .8rem;
            border-top: 1px solid var(--line);
            color: var(--muted);
            font-size: .68rem;
        }
        .preview-foot strong { color: var(--green); }

        .section-heading {
            margin: 2.75rem 0 1rem;
        }
        .section-heading h2 {
            margin: 0;
            color: var(--ink);
            font-size: 1.45rem;
            font-weight: 730;
            letter-spacing: -.045em;
        }
        .section-heading p {
            margin: .35rem 0 0;
            color: var(--muted);
            font-size: .9rem;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid var(--line);
            border-radius: 1.1rem;
            background: #fff;
            box-shadow: 0 12px 35px rgba(32, 54, 41, .045);
        }
        div[data-testid="stTextInput"] label,
        div[data-testid="stTextArea"] label {
            color: #35463c;
            font-size: .82rem;
            font-weight: 650;
        }
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {
            border-color: #dce5dc;
            border-radius: .7rem;
            background: #fbfcfa;
        }
        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stTextArea"] textarea:focus {
            border-color: #6a9c76;
            box-shadow: 0 0 0 1px #6a9c76;
        }
        div[data-testid="stButton"] > button[kind="primary"] {
            min-height: 2.8rem;
            margin-top: 1.85rem;
            border: 1px solid var(--green);
            border-radius: .7rem;
            background: var(--green);
            color: #fff;
            font-weight: 700;
            transition: background .18s ease, transform .18s ease;
        }
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            border-color: #183e2d;
            background: #183e2d;
            transform: translateY(-1px);
        }
        .input-hint {
            margin: .65rem 0 0;
            color: var(--muted);
            font-size: .75rem;
        }
        .steps {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.5rem;
            margin-top: 2rem;
        }
        .step-card {
            display: flex;
            gap: .8rem;
            align-items: flex-start;
        }
        .step-number {
            display: grid;
            flex: 0 0 1.8rem;
            height: 1.8rem;
            place-items: center;
            border-radius: .6rem;
            background: #e7eedf;
            color: var(--green);
            font-size: .72rem;
            font-weight: 800;
        }
        .step-card strong {
            display: block;
            color: var(--ink);
            font-size: .82rem;
        }
        .step-card span {
            display: block;
            margin-top: .2rem;
            color: var(--muted);
            font-size: .73rem;
            line-height: 1.45;
        }
        .draft-title {
            margin: 1.25rem 0 .35rem;
            color: var(--ink);
            font-size: 1.15rem;
            font-weight: 720;
        }
        .draft-caption { color: var(--muted); font-size: .82rem; }

        @media (max-width: 760px) {
            [data-testid="stAppViewContainer"] > .main .block-container {
                padding: 1rem 1rem 3rem;
            }
            .topbar { padding-bottom: 1.75rem; }
            .topbar-note { font-size: .6rem; }
            .hero-title { font-size: clamp(2.6rem, 12vw, 4rem); }
            .preview-card { margin: 1.5rem 0 0; transform: none; }
            .section-heading { margin-top: 2rem; }
            .steps { grid-template-columns: 1fr; gap: 1rem; }
            div[data-testid="stButton"] > button[kind="primary"] {
                margin-top: .25rem;
            }
        }
        </style>
    """, unsafe_allow_html=True)

def create_streamlit_app(llm, portfolio, clean_text):
    load_css()
    st.markdown("""
        <div class="topbar">
            <div class="brand"><div class="brand-mark">C</div><span>coldmail</span></div>
            <div class="topbar-note">AI-assisted outreach studio</div>
        </div>
    """, unsafe_allow_html=True)

    hero_copy, hero_preview = st.columns([1.2, .8], gap="large")
    with hero_copy:
        st.markdown("""
            <div class="eyebrow"><span class="eyebrow-dot"></span> PERSONALIZED OUTREACH, MADE SIMPLE</div>
            <h1 class="hero-title">Make the first email <span>feel less cold.</span></h1>
            <p class="hero-copy">Turn a job post into a thoughtful introduction, matched with the work that makes your team a fit.</p>
            <div class="hero-note"><span class="hero-note-mark">01</span> One job link in. A relevant draft out.</div>
        """, unsafe_allow_html=True)
    with hero_preview:
        st.markdown("""
            <div class="preview-card">
                <div class="preview-head"><span>PERSONALIZED EMAIL</span><span class="preview-badge">DRAFT PREVIEW</span></div>
                <div class="preview-subject">Subject: Your next engineering hire</div>
                <div class="preview-rule"></div>
                <div class="preview-body">
                    <p>Hi Hiring Team,</p>
                    <p>I came across your open role and saw an opportunity to help your team move faster with the right engineering support.</p>
                    <p>Here are a few relevant projects from our portfolio...</p>
                    <p class="preview-signature">Best,<br>Saikat</p>
                </div>
                <div class="preview-foot"><span>Tailored to the role</span><strong>READY TO REVIEW</strong></div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("""
        <div class="section-heading">
            <h2>Start with a job post</h2>
            <p>Paste a public role URL and we will shape a relevant first draft.</p>
        </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        url_col, button_col = st.columns([4, 1.35])
        with url_col:
            url_input = st.text_input(
                "Job posting URL",
                placeholder="https://careers.company.com/jobs/role",
                help="Paste the full URL of the job posting you want to respond to."
            )
        with button_col:
            submit_button = st.button("Generate my email", type="primary", use_container_width=True)
        st.markdown(
            '<p class="input-hint">Works best with a public job listing that includes the role description and required skills.</p>',
            unsafe_allow_html=True
        )

    st.markdown("""
        <div class="steps">
            <div class="step-card"><div class="step-number">01</div><div><strong>Read the role</strong><span>We extract the job details and skills.</span></div></div>
            <div class="step-card"><div class="step-number">02</div><div><strong>Find the fit</strong><span>Relevant portfolio work is matched to the role.</span></div></div>
            <div class="step-card"><div class="step-number">03</div><div><strong>Draft your note</strong><span>Review and personalize before you send.</span></div></div>
        </div>
    """, unsafe_allow_html=True)

    if submit_button and url_input:
        draft_generation = st.session_state.get("draft_generation", 0) + 1
        st.session_state["draft_generation"] = draft_generation
        st.session_state["generated_emails"] = []
        try:
            generated_emails = []

            # Progress tracking
            progress_placeholder = st.empty()
            status_placeholder = st.empty()
            
            with progress_placeholder.container():
                progress_bar = st.progress(0)
            
            # Load and process
            for i, status in enumerate([
                "Loading job posting...",
                "Analyzing content...",
                "Extracting job details...",
                "Generating email..."
            ], 1):
                status_placeholder.info(status)
                progress_bar.progress(i * 25)
                time.sleep(0.5)
                
                if i == 1:
                    loader = WebBaseLoader([url_input])
                    data = loader.load()
                    if not data:
                        st.error("Could not load content from the provided URL")
                        return
                    content = data[0].page_content
                    cleaned_content = clean_text(content)
                elif i == 2:
                    portfolio.load_portfolio()
                elif i == 3:
                    jobs = llm.extract_jobs(cleaned_content)
                    if not isinstance(jobs, list):
                        jobs = [jobs]
                elif i == 4:
                    for job in jobs:
                        skills = job.get('skills', [])
                        if isinstance(skills, list):
                            skills = ', '.join(skills)
                        links = portfolio.query_links(skills)
                        generated_emails.append(llm.write_mail(job, links))

            st.session_state["generated_emails"] = generated_emails
            
            # Clear progress indicators
            progress_placeholder.empty()
            status_placeholder.empty()
            
        except Exception as e:
            st.error(f"An Error Occurred: {str(e)}")
    elif submit_button:
        st.warning("Please enter a URL first")

    for idx, email in enumerate(st.session_state.get("generated_emails", []), 1):
        st.markdown(
            f'<div class="draft-title">Email draft {idx:02d}</div>'
            '<div class="draft-caption">Edit the copy here before using it.</div>',
            unsafe_allow_html=True
        )
        st.text_area(
            f"Email draft {idx}",
            value=email,
            height=320,
            key=f"email_draft_{st.session_state.get('draft_generation', 0)}_{idx}"
        )

if __name__ == "__main__":
    st.set_page_config(
        layout="wide",
        page_title="Cold Email Generator",
        page_icon="📧",
        initial_sidebar_state="collapsed",
        menu_items=None
    )
    
    chain = Chain()
    portfolio = Portfolio()
    create_streamlit_app(chain, portfolio, clean_text)