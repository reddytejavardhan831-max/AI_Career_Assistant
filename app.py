import streamlit as st
from parse import parse_resume
from Semantic import find_matching_jobs, find_missing_skills
from rag_langchain import ask_rag
from resume_improver import improve_resume, completeness_score

st.set_page_config(
    page_title="AI Career Assistant"
)

st.title("AI Career Assistant")
st.write(
    "An AI-based tool that reads a resume, suggests improvements, "
    "finds matching jobs and answers career questions."
)
st.caption("Built with Python, Streamlit, Google Gemini, FAISS and LangChain")

task = st.selectbox(
    "Select Task",
    [
        "Resume Parsing",
        "Resume Improvement",
        "Semantic Search",
        "RAG chatbot"
    ]
)

#-----------------------------------------------TASK 1 (Resume Parsing) -------------------------------------------------
if task == "Resume Parsing":

    st.header("Resume Parsing")

    st.write(
        "Upload a PDF resume and the important details are extracted from it "
        "and shown in a structured format."
    )
    st.caption("Concepts used: PDF text extraction, Gemini API, structured JSON output")

    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF)",
        type=["pdf"]
    )

    if uploaded_file is not None:

        st.success("Resume uploaded successfully.")

        if st.button("Start Parsing"):

            try:
                with st.spinner("Parsing your resume..."):

                    resume_data = parse_resume(uploaded_file)

            except ValueError as error:
                st.error(str(error))
                st.stop()

            except Exception:
                st.error("Could not parse the resume. Please check the PDF file and your API key.")
                st.stop()

            st.subheader("Parsed Resume")

            st.write("### Personal Information")

            col1, col2, col3 = st.columns(3)

            col1.write(f"**Name:** {resume_data.get('name') or 'Not available'}")

            col2.write(f"**Email:** {resume_data.get('email') or 'Not available'}")

            col3.write(f"**Phone:** {resume_data.get('phone') or 'Not available'}")


            st.write("### Skills")

            skills = resume_data.get("skills") or []

            if skills:
                st.write(", ".join(skills))
            else:
                st.write("Not available")


            st.write("### Education")

            education = resume_data.get("education") or []

            if education:
                for item in education:
                    st.write(f"- {item}")
            else:
                st.write("Not available")


            st.write("### Experience")

            experience = resume_data.get("experience") or []

            if experience:
                for item in experience:
                    st.write(f"- {item}")
            else:
                st.write("Not available")


            st.write("### Projects")

            projects = resume_data.get("projects") or []

            if projects:
                for item in projects:
                    st.write(f"- {item}")
            else:
                st.write("Not available")

#----------------------------------------TASK 2 (Resume Improvement) ---------------------------------------
elif task == "Resume Improvement":

    st.header("Resume Improvement")

    st.write(
        "Upload a PDF resume to check which important sections are missing "
        "and get suggestions on what to add."
    )
    st.caption("Concepts used: resume parsing, rule-based analysis")

    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF)",
        type=["pdf"]
    )

    if uploaded_file is not None:

        st.success("Resume uploaded successfully.")

        if st.button("Analyze Resume"):

            try:
                with st.spinner("Analyzing your resume..."):

                    resume_data = parse_resume(uploaded_file)

                    suggestions = improve_resume(resume_data)

                    score, found, missing = completeness_score(resume_data)

            except ValueError as error:
                st.error(str(error))
                st.stop()

            except Exception:
                st.error("Could not analyze the resume. Please check the PDF file and your API key.")
                st.stop()

            st.subheader("Resume Completeness")

            st.write(f"**Score:** {score}% ({len(found)} of {len(found) + len(missing)} sections found)")

            st.write(f"**Sections found:** {', '.join(found) if found else 'None'}")

            st.write(f"**Sections missing:** {', '.join(missing) if missing else 'None'}")

            st.caption("The score is the percentage of standard resume sections that are present.")

            st.subheader("Suggestions")

            if suggestions:

                for item in suggestions:
                    st.write(f"### {item['section']}")
                    st.write(item["suggestion"])

            else:
                st.write(
                    "Your resume contains all the major sections."
                )

#-------------------------------TASK 3 (Semantic Search) ----------------------------------------------------
elif task == "Semantic Search":

    st.header("Semantic Job Search")

    st.write(
        "Upload a PDF resume to find the jobs that best match your skills and projects, "
        "and see which skills you still need to learn."
    )
    st.caption("Concepts used: embeddings, FAISS similarity search")

    uploaded_file = st.file_uploader(
        "Upload your Resume (PDF)",
        type=["pdf"]
    )

    if uploaded_file is not None:

        st.success("Resume uploaded successfully.")

        if st.button("Start Job Matching"):

            try:
                with st.spinner("Analyzing your resume and finding matching jobs..."):

                    resume_data = parse_resume(uploaded_file)

                    current_skills = resume_data.get("skills") or []
                    projects = resume_data.get("projects") or []

                    query = f"""
                    Candidate Skills: {", ".join(current_skills)}
                    Projects: {", ".join(projects)}
                    """

                    matching_jobs = find_matching_jobs(query)

            except ValueError as error:
                st.error(str(error))
                st.stop()

            except Exception:
                st.error("Could not find matching jobs. Please check the PDF file and your API key.")
                st.stop()

            st.subheader("Top Matching Jobs")

            st.caption(
                "Match score shows how close the job is to your skills and projects "
                "(semantic similarity between the resume and the job)."
            )

            for i, job in enumerate(matching_jobs, 1):

                required_skills = [
                    skill.strip()
                    for skill in job["skills"].split(",")
                ]

                missing_skills = find_missing_skills(required_skills, current_skills)

                st.markdown(f"### {i}. {job['role']}")

                st.write(f"**Match Score:** {job['similarity_score'] * 100:.0f}%")

                st.write(f"**Required Skills:** {job['skills']}")

                st.write(
                    f"**Your Skills:** "
                    f"{', '.join(current_skills) if current_skills else 'Not available'}"
                )

                st.write(
                    f"**Skills to Learn:** "
                    f"{', '.join(missing_skills) if missing_skills else 'None, you already have all the required skills'}"
                )

                st.divider()

# ------------------------------------------ TASK 4 (RAG chatbot) ---------------------------------------------------------

elif task == "RAG chatbot":

    st.header("RAG Career Mentor")

    st.write(
        "Ask a career-related question. The answer is generated only from the "
        "career notes stored in this project."
    )
    st.caption("Concepts used: RAG, text chunking, embeddings, FAISS retrieval, Gemini")

    st.write(
        "Examples: How do I prepare for a technical interview? "
        "What should a fresher put in a resume? How do I get my first internship?"
    )

    query = st.text_input(
        "Ask a career-related question:"
    )

    if st.button("Get Answer"):

        if query.strip():

            try:
                with st.spinner("Searching the career notes..."):

                    answer, sources = ask_rag(query)

            except Exception:
                st.error("Could not get an answer. Please check your API key and try again.")
                st.stop()

            st.subheader("Answer")
            st.write(answer)

            st.subheader("Sources")
            st.caption("These are the parts of the career notes that were used to create the answer.")

            for doc in sources:
                file_name = doc.metadata.get("source", "career notes").replace("\\", "/").split("/")[-1]

                with st.expander(file_name):
                    st.write(doc.page_content)

        else:
            st.warning("Please enter a question.")
