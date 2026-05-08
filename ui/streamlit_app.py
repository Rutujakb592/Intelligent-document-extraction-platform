"""
streamlit_app.py
----------------
Streamlit frontend UI for the Document Extraction Platform.
Provides a simple web form to:
  1. Upload a document image
  2. Select the document type
  3. Send it to the FastAPI backend
  4. Display the extracted fields

Run with:
  streamlit run ui/streamlit_app.py
"""

import json                         # json: parse the extracted_data from API response
import requests                     # requests: call the FastAPI backend HTTP API
import streamlit as st              # streamlit: web UI framework


# ── Configuration ─────────────────────────────────────────────────────────────
# URL of the FastAPI backend — must match where uvicorn is running
API_BASE_URL = "http://localhost:8000/api"


# ── Page Setup ────────────────────────────────────────────────────────────────
# Configure Streamlit page title, icon, and layout
st.set_page_config(
    page_title="Document Extraction Platform",  # browser tab title
    page_icon="📄",                              # tab icon
    layout="centered",                          # center the content
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📄 Document Extraction Platform")
st.markdown(
    "Upload a document image (Aadhaar, Driving Licence, Passport, Invoice) "
    "and we'll extract the key fields automatically using **OCR + AI**."
)

st.divider()   # visual separator


# ── Upload Form ───────────────────────────────────────────────────────────────
st.subheader("Step 1: Choose Document Type")

# Dropdown to select document type
document_type = st.selectbox(
    label="Document Type",
    options=["aadhaar", "driving", "passport", "invoice"],   # supported types
    format_func=lambda x: {                                  # human-readable labels
        "aadhaar": "🪪 Aadhaar Card",
        "driving": "🚗 Driving Licence",
        "passport": "📕 Passport",
        "invoice": "🧾 Invoice",
    }.get(x, x),
)

st.subheader("Step 2: Upload Document Image")

# File uploader — accepts common image formats
uploaded_file = st.file_uploader(
    label="Upload Image",
    type=["jpg", "jpeg", "png", "bmp", "tiff"],  # allowed file formats
    help="Upload a clear scan or photo of the document.",
)

# Show a preview of the uploaded image
if uploaded_file:
    st.image(uploaded_file, caption="Uploaded Document", use_column_width=True)


# ── Extract Button ────────────────────────────────────────────────────────────
st.subheader("Step 3: Extract Fields")

if st.button("🔍 Extract Document Fields", type="primary", use_container_width=True):

    # Validate that the user has uploaded a file
    if not uploaded_file:
        st.error("Please upload a document image first.")
    else:
        # Show a spinner while waiting for the API response
        with st.spinner("Processing document... this may take a few seconds."):
            try:
                # Send the file to the FastAPI /api/extract endpoint
                response = requests.post(
                    url=f"{API_BASE_URL}/extract",
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                    data={"document_type": document_type},  # form field
                    timeout=60,         # wait up to 60 seconds for slow LLM response
                )

                if response.status_code == 200:
                    # ── Success ───────────────────────────────────────────────
                    result = response.json()  # parse JSON response

                    st.success(f"✅ Extraction complete! (Document ID: {result['document_id']})")
                    st.divider()

                    # Display extracted fields in a clean table
                    st.subheader("📋 Extracted Fields")

                    fields = result.get("fields", {})

                    if fields:
                        # Show each field as a metric card
                        for field_name, field_value in fields.items():
                            # Format field name: replace underscores with spaces, title case
                            label = field_name.replace("_", " ").title()
                            value = str(field_value) if field_value is not None else "Not found"
                            st.metric(label=label, value=value)
                    else:
                        st.warning("No fields were extracted. The image may be unclear.")

                else:
                    # ── API Error ─────────────────────────────────────────────
                    error_detail = response.json().get("detail", "Unknown error")
                    st.error(f"❌ API Error ({response.status_code}): {error_detail}")

            except requests.exceptions.ConnectionError:
                # FastAPI server is not running
                st.error(
                    "❌ Cannot connect to the API. "
                    "Please make sure the FastAPI server is running:\n\n"
                    "`uvicorn app.main:app --reload`"
                )
            except Exception as e:
                # Any other unexpected error
                st.error(f"❌ Unexpected error: {e}")


# ── Recent Documents ──────────────────────────────────────────────────────────
st.divider()
st.subheader("📁 Recent Documents")

if st.button("🔄 Load Recent Documents", use_container_width=True):
    try:
        # Call the FastAPI /api/documents endpoint to get recent records
        response = requests.get(f"{API_BASE_URL}/documents", timeout=10)

        if response.status_code == 200:
            documents = response.json()

            if documents:
                for doc in documents:
                    # Show each document as an expander card
                    with st.expander(
                        f"📄 {doc['filename']} — {doc['document_type'].upper()} "
                        f"| ID: {doc['id']} | {doc['status'].upper()}"
                    ):
                        # Parse and display extracted data if available
                        if doc.get("extracted_data"):
                            try:
                                data = json.loads(doc["extracted_data"])
                                st.json(data)           # render JSON nicely
                            except json.JSONDecodeError:
                                st.text(doc["extracted_data"])
                        else:
                            st.info("No extracted data available.")
            else:
                st.info("No documents have been processed yet.")

        else:
            st.error(f"Failed to load documents: {response.status_code}")

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to API. Is the FastAPI server running?")
