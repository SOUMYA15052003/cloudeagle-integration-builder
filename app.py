
import streamlit as st

from agents.analyzer import analyze_documentation
from agents.code_generator import generate_integration_code
from backend.sandbox_runner import (
    validate_generated_code,
    run_mock_tests
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CloudEagle | Integration Builder",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #f7f8fc;
}

[data-testid="stSidebar"] {
    background-color: #101828;
}

[data-testid="stSidebar"] * {
    color: white;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: white;
    padding: 12px 0 25px 0;
}

.welcome {
    font-size: 29px;
    font-weight: 750;
    color: #172033;
}

.subtitle {
    color: #667085;
    font-size: 14px;
    margin-bottom: 25px;
}

.metric-card {
    background: white;
    border: 1px solid #eaecf0;
    border-radius: 12px;
    padding: 20px;
    min-height: 115px;
}

.metric-label {
    color: #667085;
    font-size: 14px;
}

.metric-value {
    color: #101828;
    font-size: 29px;
    font-weight: 750;
    margin-top: 8px;
}

.section-title {
    font-size: 19px;
    font-weight: 700;
    color: #172033;
    margin: 20px 0 12px 0;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "page": "Dashboard",
    "analysis_result": None,
    "generated_code": None,
    "validation_done": False,
    "validation_results": [],
    "mock_tests_done": False,
    "mock_results": [],
    "warnings_acknowledged": False,
    "mock_record_cap": 10
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">☁ CloudEagle</div>',
        unsafe_allow_html=True
    )

    st.caption("WORKSPACE")

    navigation = [
        ("▦  Dashboard", "Dashboard"),
        ("＋  Create Integration", "Create Integration"),
        ("⌘  Integrations", "Integrations"),
        ("◷  Activity Logs", "Activity Logs"),
        ("⚙  Settings", "Settings")
    ]

    for label, page in navigation:

        if st.button(label, use_container_width=True):
            st.session_state.page = page
            st.rerun()

    st.divider()

    st.markdown("**JD  Jordan Davis**")
    st.caption("Workspace Administrator")


# =====================================================
# DASHBOARD
# =====================================================

if st.session_state.page == "Dashboard":

    col1, col2 = st.columns([3, 1])

    with col1:

        st.markdown(
            '<div class="welcome">Dashboard</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="subtitle">Manage and monitor your SaaS integrations.</div>',
            unsafe_allow_html=True
        )

    with col2:

        if st.button(
            "＋ Create Integration",
            type="primary",
            use_container_width=True
        ):
            st.session_state.page = "Create Integration"
            st.rerun()

    metrics = [
        ("Total Integrations", "12", "Across your workspace"),
        ("Active Integrations", "9", "Currently connected"),
        ("Pending Review", "2", "Require your attention"),
        ("Failed Tests", "1", "Needs investigation")
    ]

    columns = st.columns(4)

    for column, (label, value, description) in zip(columns, metrics):

        with column:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{description}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Recent Integrations</div>',
        unsafe_allow_html=True
    )

    integration_data = [
        ("🟢", "Slack", "OAuth 2.0", "Active", "Dec 15, 2026"),
        ("🟢", "Google Workspace", "OAuth 2.0", "Active", "Dec 14, 2026"),
        ("🟡", "Calendly", "Needs verification", "Pending Review", "Dec 16, 2026"),
        ("🟢", "Microsoft Teams", "OAuth 2.0", "Active", "Dec 12, 2026")
    ]

    for icon, name, auth, status, date in integration_data:

        with st.container(border=True):

            c1, c2, c3, c4 = st.columns([2, 2, 2, 2])

            with c1:
                st.markdown(f"**{icon} {name}**")

            with c2:
                st.caption("Authentication")
                st.write(auth)

            with c3:
                st.caption("Status")
                st.write(status)

            with c4:
                st.caption("Last updated")
                st.write(date)

    st.markdown(
        '<div class="section-title">Recent Activity</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.write("🟢 **Slack integration** successfully connected")
        st.caption("Today · 9:30 AM")

        st.divider()

        st.write("🟡 **Calendly integration** waiting for review")
        st.caption("Yesterday · 4:15 PM")

        st.divider()

        st.write("🔵 **Google Workspace** API documentation analyzed")
        st.caption("Yesterday · 11:20 AM")


# =====================================================
# CREATE INTEGRATION
# =====================================================

elif st.session_state.page == "Create Integration":

    st.title("Create Integration")

    st.caption(
        "Connect a SaaS application to your CloudEagle workspace."
    )

    st.progress(0.2, text="Step 1 of 5 · Integration details")

    with st.container(border=True):

        st.subheader("Application Details")

        app_name = st.text_input(
            "Application name",
            placeholder="e.g. Calendly"
        )

        docs_url = st.text_input(
            "API documentation URL",
            placeholder="https://developer.example.com/docs"
        )

        auth_method = st.selectbox(
            "Authentication method",
            [
                "Select authentication",
                "OAuth 2.0",
                "Personal Access Token",
                "API Key"
            ]
        )

        st.info(
            "Credentials will be stored securely in a secrets vault. "
            "Do not paste passwords, API keys, or tokens into this form."
        )

        if st.button("Analyze Documentation →", type="primary"):

            if not app_name or not docs_url:

                st.error(
                    "Please enter the application name and documentation URL."
                )

            elif auth_method == "Select authentication":

                st.error("Please select an authentication method.")

            elif not docs_url.startswith(("https://", "http://")):

                st.error("Please enter a valid documentation URL.")

            else:

                st.session_state.app_name = app_name
                st.session_state.docs_url = docs_url
                st.session_state.auth_method = auth_method

                # Reset old workflow results
                st.session_state.analysis_result = None
                st.session_state.generated_code = None
                st.session_state.validation_done = False
                st.session_state.mock_tests_done = False
                st.session_state.warnings_acknowledged = False

                st.session_state.page = "Documentation Analysis"
                st.rerun()


# =====================================================
# DOCUMENTATION ANALYSIS
# =====================================================

elif st.session_state.page == "Documentation Analysis":

    st.title("Documentation Analysis")

    st.caption(
        "Review the API capabilities identified for your integration."
    )

    st.progress(0.4, text="Step 2 of 5 · Analyze documentation")

    app_name = st.session_state.get("app_name", "")
    docs_url = st.session_state.get("docs_url", "")
    auth_method = st.session_state.get("auth_method", "")

    st.info(f"Analyzing documentation for **{app_name}**")

    st.markdown("### Documentation details")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Application**")
        st.write(app_name)

    with col2:
        st.write("**Authentication selected**")
        st.write(auth_method)

    st.write("**Documentation URL**")
    st.markdown(f"[Open API documentation]({docs_url})")

    st.divider()

    if st.button("Analyze Documentation", type="primary"):

        try:

            with st.spinner("Preparing documentation analysis..."):

                result = analyze_documentation(
                    app_name,
                    docs_url,
                    auth_method
                )

            # Preserve URL for code generation
            if isinstance(result, dict):
                result["docs_url"] = docs_url
                result.setdefault("app_name", app_name)

            st.session_state.analysis_result = result

            st.success("AI documentation analysis completed!")

        except Exception as error:

            st.error(f"Analysis failed: {error}")

    if st.session_state.analysis_result is not None:

        result = st.session_state.analysis_result

        if result.get("is_demo", True):

            st.warning(
                "Demo mode: Findings are illustrative and must be verified."
            )

        else:

            st.success(
                "Gemini analysis completed. Review the evidence before proceeding."
            )

        st.markdown("### Detected API capabilities")

        findings = result.get("findings", [])

        for item in findings:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:

                    st.markdown(f"**{item.get('category', 'Finding')}**")

                    st.write(item.get("finding", "No details available."))

                with col2:

                    confidence = item.get("confidence", "Verify")

                    if confidence == "High":
                        st.success(confidence)
                    else:
                        st.warning(confidence)

                st.caption("Evidence from documentation")

                st.write(
                    item.get("evidence") or "No supporting quote returned."
                )

                source = item.get("source")

                if source:
                    st.markdown(f"[View source documentation]({source})")

        st.divider()

        st.markdown("### Analysis summary")

        st.write(f"Application: {app_name}")
        st.write(f"Findings: {len(findings)}")

        verified_count = sum(
            1 for item in findings
            if item.get("confidence") == "High"
        )

        st.write(f"High-confidence findings: {verified_count}")

        if st.button("Continue to Code Generation →"):

            st.session_state.page = "Generated Code"
            st.rerun()

    if st.button("← Back to Dashboard"):

        st.session_state.page = "Dashboard"
        st.rerun()


# =====================================================
# GENERATED CODE
# =====================================================

elif st.session_state.page == "Generated Code":

    st.title("Generated Integration Code")

    st.caption(
        "Review Python integration code generated by Gemini."
    )

    st.progress(0.6, text="Step 3 of 5 · Review generated code")

    analysis = st.session_state.analysis_result

    if not analysis:

        st.warning("Please analyze the documentation first.")

    elif analysis.get("is_demo", True):

        st.warning(
            "Your analysis contains placeholder findings. "
            "Run real Gemini analysis before generating code."
        )

    else:

        st.write("Application:", analysis.get("app_name"))

        if st.button(
            "Generate Python Integration Code",
            type="primary"
        ):

            try:

                with st.spinner("Gemini is generating Python code..."):

                    generated_code = generate_integration_code(
                        analysis.get("app_name", st.session_state.app_name),
                        analysis.get("docs_url", st.session_state.docs_url),
                        analysis.get("findings", [])
                    )

                    st.session_state.generated_code = generated_code

                    # Reset previous sandbox results
                    st.session_state.validation_done = False
                    st.session_state.mock_tests_done = False
                    st.session_state.warnings_acknowledged = False

                st.success("Code generated successfully!")

            except Exception as error:

                st.error(f"Generation failed: {error}")

        if st.session_state.generated_code:

            code = st.session_state.generated_code

            st.subheader("Generated Python Code")

            st.code(
                code,
                language="python",
                line_numbers=True
            )

            if st.button("Validate Python Syntax"):

                try:

                    compile(code, "<generated_code>", "exec")

                    st.success("Python syntax check passed!")

                except SyntaxError as error:

                    st.error(
                        f"Syntax error on line {error.lineno}: {error.msg}"
                    )

            st.download_button(
                "Download Python Code",
                data=code,
                file_name="generated_integration.py",
                mime="text/x-python"
            )

            st.info(
                "The generated code has not been executed. "
                "API functionality still needs testing."
            )

            if st.button("Continue to Sandbox Testing →"):

                st.session_state.page = "Sandbox Testing"
                st.rerun()

    if st.button("← Back to Documentation"):

        st.session_state.page = "Documentation Analysis"
        st.rerun()


# =====================================================
# SANDBOX TESTING
# =====================================================

elif st.session_state.page == "Sandbox Testing":

    st.title("Sandbox Testing")

    st.caption(
        "Test your generated integration safely before production."
    )

    st.progress(0.8, text="Step 4 of 5 · Sandbox testing")

    generated_code = st.session_state.generated_code

    if not generated_code:

        st.warning(
            "Generate integration code before starting sandbox tests."
        )

        if st.button("← Back to Generated Code"):

            st.session_state.page = "Generated Code"
            st.rerun()

    else:

        st.markdown("### Sandbox configuration")

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Application**")

            st.write(
                st.session_state.get("app_name", "Unknown")
            )

        with col2:

            st.write("**Environment**")

            st.info("Isolated mock environment")

        record_cap = st.selectbox(
            "Maximum mock records",
            [10, 25, 50, 100],
            index=0
        )

        st.caption(
            "Record cap: maximum number of sample records used in this test."
        )

        st.divider()

        # SECURITY VALIDATION

        st.markdown("### 1. Security and code validation")

        if st.button("Run validation", type="primary"):

            try:

                results = validate_generated_code(generated_code)

                st.session_state.validation_results = results
                st.session_state.validation_done = True
                st.session_state.warnings_acknowledged = False

            except Exception as error:

                st.error(f"Validation failed: {error}")

        if st.session_state.validation_done:

            for result in st.session_state.validation_results:

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.write(f"**{result['check']}**")

                        st.caption(result["details"])

                    with col2:

                        if result["status"] == "PASS":

                            st.success("PASS")

                        elif result["status"] == "FAIL":

                            st.error("FAIL")

                        else:

                            st.warning("REVIEW")

        st.divider()

        # MOCK API TESTS

        st.markdown("### 2. Mock API tests")

        if st.button("Run sandbox tests"):

            try:

                with st.spinner("Running simulated tests..."):

                    st.session_state.mock_results = run_mock_tests()

                    st.session_state.mock_record_cap = record_cap

                    st.session_state.mock_tests_done = True

                    st.session_state.warnings_acknowledged = False

            except Exception as error:

                st.error(f"Sandbox tests failed: {error}")

        if st.session_state.mock_tests_done:

            st.success("Mock test run completed.")

            st.write("**Environment:** Mock sandbox")

            st.write(
                f"**Record cap:** {st.session_state.mock_record_cap}"
            )

            for test in st.session_state.mock_results:

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.write(f"**{test['test']}**")

                        st.caption(test["details"])

                    with col2:

                        if test["status"] == "PASS":

                            st.success("PASS")

                        else:

                            st.warning("REVIEW")

            # REQUEST AND RESPONSE LOG

            st.markdown("### 3. Sample request and response log")

            mock_log = f"""
REQUEST
GET /users
Environment: MOCK
Record cap: {st.session_state.mock_record_cap}

RESPONSE
HTTP 200 OK
Content-Type: application/json

{{
    "collection": [
        {{"id": "user_001", "name": "Sample User 1"}},
        {{"id": "user_002", "name": "Sample User 2"}}
    ],
    "pagination": {{
        "next_page": "mock_page_2"
    }}
}}

NOTE: This is a simulated response, not a real Calendly API response.
"""

            st.code(mock_log, language="json")

        st.divider()

        # WARNINGS

        st.markdown("### 4. Warnings and approval")

        warnings = []

        if not st.session_state.validation_done:

            warnings.append(
                "Code validation has not been completed."
            )

        else:

            for result in st.session_state.validation_results:

                if result["status"] != "PASS":

                    warnings.append(
                        f"{result['check']}: {result['details']}"
                    )

        if not st.session_state.mock_tests_done:

            warnings.append(
                "Mock sandbox tests have not been completed."
            )

        else:

            for result in st.session_state.mock_results:

                if result["status"] != "PASS":

                    warnings.append(
                        f"{result['test']}: {result['details']}"
                    )

        if warnings:

            st.warning(
                "Review the following items before deployment:"
            )

            for warning in warnings:

                st.write("⚠️ " + warning)

            acknowledged = st.checkbox(
                "I have reviewed these warnings and understand "
                "that they still require resolution or explicit approval."
            )

            if st.button("Acknowledge warnings"):

                if acknowledged:

                    st.session_state.warnings_acknowledged = True

                    st.success("Warnings acknowledged.")

                else:

                    st.error(
                        "Please confirm that you have reviewed the warnings."
                    )

        else:

            st.success("All prototype checks passed.")

        if st.session_state.warnings_acknowledged:

            st.info(
                "Warnings acknowledged. They are not automatically resolved."
            )

        st.divider()

        # NEXT STEP

        st.markdown("### 5. Next step")

        if st.button("← Back to Generated Code"):

            st.session_state.page = "Generated Code"
            st.rerun()

        if st.button(
            "Continue to Deployment →",
            type="primary"
        ):

            if warnings and not st.session_state.warnings_acknowledged:

                st.error(
                    "Review and acknowledge the warnings before proceeding."
                )

            else:

                st.session_state.page = "Deployment"
                st.rerun()


# =====================================================
# DEPLOYMENT
# =====================================================

elif st.session_state.page == "Deployment":

    st.title("Production Deployment")

    st.progress(1.0, text="Step 5 of 5 · Deployment")

    st.warning(
        "Production deployment is simulated in this prototype. "
        "No real application or customer data will be modified."
    )

    st.subheader("Deployment approval")

    st.write("**Integration owner:** Jordan Davis")

    st.write("**Second administrator approval:** Pending")

    st.info(
        "A second administrator must approve before production deployment."
    )

    st.markdown("### Deployment strategy")

    st.write("Initial rollout: 10% of users")

    st.write("Monitoring: API errors and failed requests")

    st.write("Rollback: Available in the deployment control system (simulated)")

    st.write("Audit log: Deployment activity will be recorded (simulated)")

    st.divider()

    st.warning(
        "This prototype does not perform a real production deployment."
    )

    if st.button("← Back to Sandbox Testing"):

        st.session_state.page = "Sandbox Testing"
        st.rerun()


# =====================================================
# FALLBACK
# =====================================================

else:

    st.title("Page not found")

    if st.button("Return to Dashboard"):

        st.session_state.page = "Dashboard"
        st.rerun()

