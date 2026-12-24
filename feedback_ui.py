import streamlit as st

from api_client import (
    verify_analysis_api,
    list_feedback_api,
    embed_feedback_api,
    revoke_feedback_api,
)


def show_api_error(response):

    if response.get("error"):
        st.error(response["error"])
        return True

    return False


# ==========================================
# 1. EMBEDDING CONSENT
# ==========================================

def render_feedback_embedding(record, scope):

    feedback_id = record["feedback_id"]
    token = st.session_state.token

    if record.get("embedding_ready"):

        st.success("Semantic retrieval is enabled.")

        st.caption(
            f"Embedding model: "
            f"{record.get('embedding_model') or 'Stored'}"
        )

        return

    st.info(
        "Feedback is verified but not yet available "
        "for semantic retrieval."
    )

    consent = st.checkbox(
        "I consent to sending this historical business "
        "question to Gemini to generate its embedding.",
        key=f"{scope}_embed_consent_{feedback_id}",
    )

    if st.button(
        "Generate embedding",
        disabled=not consent,
        key=f"{scope}_embed_{feedback_id}",
        width="stretch",
    ):

        with st.spinner("Generating semantic embedding..."):

            response = embed_feedback_api(
                token,
                feedback_id,
            )

        if not show_api_error(response):
            st.rerun()


# ==========================================
# 2. BUSINESS CORRECTNESS VERIFICATION
# ==========================================

def render_business_verification(result, scope="query"):

    if not (
        result.get("executed") is True
        and result.get("human_approved") is True
    ):
        return

    approval_id = result["approval_id"]
    token = st.session_state.token

    st.divider()
    st.subheader("Verify business correctness")

    st.caption(
        "Execution approval confirms permission to run SQL. "
        "Business verification confirms that its logic and "
        "results satisfy the analytical requirements."
    )

    response = list_feedback_api(token)

    if show_api_error(response):
        return

    existing = next(
        (
            record
            for record in response.get("records", [])
            if record["approval_id"] == approval_id
        ),
        None,
    )

    # Display existing verification.

    if existing:

        st.success("Analyst-verified analysis")

        st.write(existing["analyst_explanation"])

        st.caption(
            f"Feedback ID: {existing['feedback_id']}"
        )

        render_feedback_embedding(
            existing,
            scope=scope,
        )

        return

    # Create a new verified example.

    explanation = st.text_area(
        "Analyst explanation",
        placeholder=(
            "Explain why the joins, filters, aggregation "
            "and business logic are correct."
        ),
        max_chars=2000,
        height=120,
        key=f"{scope}_verify_explanation_{approval_id}",
    )

    confirmed = st.checkbox(
        "I have reviewed the SQL and results and confirm "
        "that they satisfy the business requirements.",
        key=f"{scope}_verify_confirm_{approval_id}",
    )

    if st.button(
        "Save verified feedback",
        type="primary",
        width="stretch",
        disabled=not confirmed or not explanation.strip(),
        key=f"{scope}_verify_save_{approval_id}",
    ):

        with st.spinner("Saving verified knowledge..."):

            response = verify_analysis_api(
                token,
                approval_id,
                explanation.strip(),
            )

        if not show_api_error(response):
            st.rerun()


# ==========================================
# 3. VERIFIED KNOWLEDGE MANAGEMENT
# ==========================================

def render_verified_knowledge():

    st.title("Verified Knowledge")

    st.caption(
        "Manage your private, analyst-verified "
        "SQL examples for future retrieval."
    )

    token = st.session_state.token

    with st.spinner("Loading verified knowledge..."):

        response = list_feedback_api(token)

    if show_api_error(response):
        return

    records = response.get("records", [])

    embedded = sum(
        bool(record.get("embedding_ready"))
        for record in records
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Verified examples", len(records))
    col2.metric("Embedded", embedded)
    col3.metric(
        "Awaiting embedding",
        len(records) - embedded,
    )

    if len(records) == 500:
        st.caption(
            "Showing the latest 500 active examples."
        )

    st.divider()

    if not records:

        st.info(
            "No verified knowledge yet. Execute an "
            "approved analysis and verify its business "
            "correctness in Query Studio or Analysis History."
        )

        return

    search = st.text_input(
        "Search verified knowledge",
        placeholder="Search questions or explanations...",
        key="knowledge_search",
    ).strip().lower()

    embedding_filter = st.selectbox(
        "Embedding status",
        [
            "All examples",
            "Embedding ready",
            "Awaiting embedding",
        ],
        key="knowledge_embedding_filter",
    )

    filtered = []

    for record in records:

        searchable = (
            record.get("question", "")
            + " "
            + record.get("analyst_explanation", "")
        ).lower()

        if search and search not in searchable:
            continue

        ready = bool(record.get("embedding_ready"))

        if embedding_filter == "Embedding ready" and not ready:
            continue

        if embedding_filter == "Awaiting embedding" and ready:
            continue

        filtered.append(record)

    st.caption(f"Showing {len(filtered)} matching examples")

    for record in filtered:

        feedback_id = record["feedback_id"]

        with st.container(border=True):

            st.markdown("**Business question**")
            st.write(record["question"])

            st.caption(
                f"Feedback #{feedback_id} | "
                f"Verified: {record.get('created_at', '')}"
            )

            st.markdown("**Analyst explanation**")
            st.write(record["analyst_explanation"])

            with st.expander("View verified SQL"):

                st.code(
                    record["approved_sql"],
                    language="sql",
                )

            original = record.get("original_sql")

            if original and original != record["approved_sql"]:

                with st.expander("View original AI-generated SQL"):

                    st.code(
                        original,
                        language="sql",
                    )

            render_feedback_embedding(
                record,
                scope="knowledge",
            )

            st.divider()

            with st.expander("Revoke verified feedback"):

                st.warning(
                    "Revocation excludes this example from "
                    "future retrieval. Existing analyses "
                    "remain stored. This action cannot "
                    "currently be undone."
                )

                confirmed = st.checkbox(
                    "Confirm revocation",
                    key=f"revoke_confirm_{feedback_id}",
                )

                if st.button(
                    "Revoke feedback",
                    disabled=not confirmed,
                    key=f"revoke_feedback_{feedback_id}",
                    width="stretch",
                ):

                    response = revoke_feedback_api(
                        token,
                        feedback_id,
                    )

                    if not show_api_error(response):
                        st.rerun()
