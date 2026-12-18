import streamlit as st
from google import genai
from urllib.parse import urlparse

st.set_page_config(
    page_title="Phishing Link & Lookalike Website X-Ray",
    page_icon="🔗",
    initial_sidebar_state="expanded"
)

st.title("🔗 Phishing Link & Lookalike Website X-Ray")
st.write("Paste any suspicious SMS, WhatsApp, or email link safely below—without clicking it—to expose fake lookalike websites.")

# Sidebar Settings (Secret key stays 100% hidden on the server)
st.sidebar.header("⚙️ Settings")
language = st.sidebar.selectbox("Explain results in:", ["English", "Kannada", "Hindi"])

custom_key = st.sidebar.text_input("Optional: Use your own Gemini API Key", type="password")
api_key = custom_key if custom_key else st.secrets.get("GEMINI_API_KEY", "")

st.sidebar.markdown("---")
st.sidebar.caption("🚨 **India Cyber Crime Helpline:** Call **1930** or visit **cybercrime.gov.in** if you lost money to a scam.")

st.info("🔒 **Safe Mode:** Our X-Ray inspects the text anatomy of the link without ever opening or visiting the dangerous website.")

# Sample Suspicious Links for Quick Testing
sample_links = {
    "Select a sample suspicious link (optional)...": "",
    "Fake Bank KYC Link": "http://update-account2026.xyz",
    "Fake BESCOM Electricity Disconnect": "https://quick-alert.top",
    "Fake Amazon Spin & Win": "http://amaz0n-india-rewards.in"
}

selected_sample = st.selectbox("Try a sample phishing link:", list(sample_links.keys()))
raw_url = st.text_input(
    "Paste suspicious URL here:",
    value=sample_links[selected_sample],
    placeholder="e.g., http://sbi-kyc-update.xyz"
)

if st.button("Run Link X-Ray", type="primary"):
    if not api_key:
        st.error("API key is missing. Please add GEMINI_API_KEY in Streamlit Secrets or enter a key in the sidebar.")
    elif not raw_url.strip():
        st.warning("Please paste a link first.")
    else:
        # 1. Safe Python URL Anatomy Breakdown
        clean_url = raw_url.strip()
        if not clean_url.startswith(("http://", "https://")):
            clean_url = "http://" + clean_url

        parsed = urlparse(clean_url)
        domain = parsed.netloc.lower()
        path = parsed.path if parsed.path else "/"

        st.subheader("🔬 Technical URL X-Ray")
        col1, col2, col3 = st.columns(3)
        col1.metric("Connection", "⚠️ Unencrypted (HTTP)" if parsed.scheme == "http" else "🔒 HTTPS")
        col2.metric("Actual Host Domain", domain if domain else "Invalid URL")
        col3.metric("Page Path", path[:20] + "..." if len(path) > 20 else path)

        # Quick Rule-Based Red Flags
        quick_flags = []
        risky_tlds = (".xyz", ".top", ".click", ".tk", ".ml", ".ga", ".cf", ".gq", ".icu")
        if parsed.scheme == "http":
            quick_flags.append("Uses unencrypted **HTTP** instead of secure HTTPS.")
        if domain.endswith(risky_tlds):
            quick_flags.append(f"Uses a high-risk domain ending (**{domain.split('.')[-1]}**) commonly abused by scammers.")
        if domain.count(".") >= 3:
            quick_flags.append("Uses **multiple deceptive subdomains** to hide the real website owner.")
        if any(char.isdigit() for char in domain):
            quick_flags.append("Contains **numbers inside the domain name** (common in fake lookalike domains).")

        if quick_flags:
            st.error("🚨 **Instant Technical Warnings Detected:**\n" + "\n".join([f"- {f}" for f in quick_flags]))

        # 2. AI Deep Phishing Analysis
        with st.spinner("Running AI phishing & brand-impersonation check..."):
            client = genai.Client(api_key=api_key)
            prompt = f"""
            You are a cybersecurity expert protecting everyday Indian users from phishing links and lookalike websites.
            Do NOT visit the URL; analyze only the text structure of this link: "{raw_url}"
            Respond in {language} using clear, beginner-friendly bullet points:

            1. **Threat Verdict:** Choose one (Dangerous Phishing Link, Suspicious / Do Not Trust, or Looks Like an Official Domain).
            2. **Who Is It Impersonating?** Identify if it is pretending to be a bank, government portal, utility (like BESCOM), or shopping site, and point out any spelling tricks (typosquatting) or fake subdomains.
            3. **What Scammers Try to Steal:** Explain what usually happens if someone clicks this link (e.g., OTP theft, UPI PIN scam, fake APK download).
            4. **Official Safe Alternative:** Give the real, official website or helpline the user should use instead.
            """

            models_to_try = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash-lite"]
            response = None
            last_error = ""

            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )
                    break
                except Exception as e:
                    last_error = str(e)
                    continue

            if response and response.text:
                st.success("X-Ray Complete!")
                st.markdown(response.text)
            else:
                st.warning("AI servers are busy right now. Please wait 10 seconds and try again.")
                with st.expander("Technical details"):
                    st.code(last_error)
