
import streamlit as st
import tempfile
import os
from utils.video_utils import extract_frames
from utils.ai_utils import analyze_video_with_ai

st.set_page_config(page_title="AI Video Detective", page_icon="🕵️‍♂️", layout="wide")

# Initialize session state for results
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'video_file' not in st.session_state:
    st.session_state.video_file = None

# Sidebar navigation
with st.sidebar:
    st.title("🕵️‍♂️ Navigation")
    page = st.radio("Go to:", ["📤 Upload & Analyze", "📊 Dashboard", "🔍 Deep Dive", "ℹ️ About"])

# PAGE 1: Upload & Analyze
if page == "📤 Upload & Analyze":
    st.title("🕵️‍♂️ AI Video Detective")
    st.markdown("Upload a video to analyze what's happening frame by frame")
    
    uploaded = st.file_uploader("Upload a video", type=["mp4","mov","avi","mkv"])

    if uploaded:
        st.session_state.video_file = uploaded
        st.video(uploaded)
        
        if st.button("Analyze What Happened 🚀", type="primary"):
            with st.spinner("🔬 Analyzing video frames..."):
                tmp = tempfile.mkdtemp()
                video_path = os.path.join(tmp, uploaded.name)
                with open(video_path, "wb") as f:
                    f.write(uploaded.read())

                frames = extract_frames(video_path, os.path.join(tmp, "frames"), fps_sample=0.5)
                result = analyze_video_with_ai(frames[:10])
                st.session_state.analysis_result = result

            st.success("✅ Analysis complete! Check the Dashboard or Deep Dive tabs.")

# PAGE 2: Dashboard
elif page == "📊 Dashboard":
    st.title("📊 Analysis Dashboard")
    
    if st.session_state.analysis_result is None:
        st.warning("⚠️ No analysis available. Please upload and analyze a video first.")
    else:
        result = st.session_state.analysis_result
        
        # Display video if available
        if st.session_state.video_file:
            with st.expander("📹 View Video"):
                st.video(st.session_state.video_file)
        
        # Overall Summary
        st.subheader("📌 Overall Summary")
        st.info(result.get("overall_summary",""))

        # Timeline
        st.subheader("⏱ Timeline")
        timeline = result.get("timeline",[])
        if timeline:
            for event in timeline:
                with st.container():
                    st.markdown(f"**{event.get('time_range','')}** – {event.get('event','')}")
                    st.write(event.get("details",""))
                    st.divider()
        else:
            st.write("No timeline events detected")

        # Actors and Objects
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("👥 Actors")
            actors = result.get("actors",[])
            if actors:
                for actor in actors:
                    st.markdown(f"• {actor}")
            else:
                st.write("No actors detected")
                
        with col2:
            st.subheader("🎯 Objects")
            objects = result.get("objects",[])
            if objects:
                for obj in objects:
                    st.markdown(f"• {obj}")
            else:
                st.write("No objects detected")

        # Cause & Effect
        st.subheader("🔗 Cause → Effect")
        cause_effect = result.get("cause_effect",[])
        if isinstance(cause_effect, list) and len(cause_effect) > 0:
            for ce in cause_effect:
                if isinstance(ce, dict):
                    st.markdown(f"• **Cause:** {ce.get('cause','')} → **Effect:** {ce.get('effect','')}")
                else:
                    st.write(f"• {ce}")
        else:
            st.write(cause_effect if cause_effect else "No cause-effect relationships detected")

# PAGE 3: Deep Dive
elif page == "🔍 Deep Dive":
    st.title("🔍 Deep Dive Analysis")
    
    if st.session_state.analysis_result is None:
        st.warning("⚠️ No analysis available. Please upload and analyze a video first.")
    else:
        result = st.session_state.analysis_result
        
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Full Timeline", "👥 Actor Analysis", "🎯 Object Tracking", "🧠 Reasoning"])
        
        # Tab 1: Full Timeline
        with tab1:
            st.markdown("### Complete Timeline Breakdown")
            timeline = result.get("timeline",[])
            if timeline:
                for i, event in enumerate(timeline, 1):
                    with st.expander(f"Event {i}: {event.get('time_range','')} - {event.get('event','')}"):
                        st.markdown(f"**Time Range:** {event.get('time_range','')}")
                        st.markdown(f"**Event:** {event.get('event','')}")
                        st.markdown(f"**Details:** {event.get('details','')}")
            else:
                st.info("No timeline events available")
        
        # Tab 2: Actor Analysis
        with tab2:
            st.markdown("### Actor Details")
            actors = result.get("actors",[])
            if actors:
                for i, actor in enumerate(actors, 1):
                    st.markdown(f"**{i}.** {actor}")
            else:
                st.info("No actors detected in the video")
        
        # Tab 3: Object Tracking
        with tab3:
            st.markdown("### Detected Objects")
            objects = result.get("objects",[])
            if objects:
                for i, obj in enumerate(objects, 1):
                    st.markdown(f"**{i}.** {obj}")
            else:
                st.info("No objects detected in the video")
        
        # Tab 4: Reasoning
        with tab4:
            st.markdown("### Cause & Effect Chain")
            cause_effect = result.get("cause_effect",[])
            if isinstance(cause_effect, list) and len(cause_effect) > 0:
                for i, ce in enumerate(cause_effect, 1):
                    if isinstance(ce, dict):
                        st.markdown(f"**Chain {i}:**")
                        st.markdown(f"🔵 **Cause:** {ce.get('cause','')}")
                        st.markdown(f"🔴 **Effect:** {ce.get('effect','')}")
                        st.divider()
            else:
                st.info("No cause-effect relationships detected")
            
            st.markdown("### Summary")
            st.write(result.get("overall_summary",""))

# PAGE 4: About
elif page == "ℹ️ About":
    st.title("ℹ️ About AI Video Detective")
    
    st.markdown("""
    ### What is Video Detective?
    
    AI Video Detective is an **agentic AI system** that autonomously analyzes videos to understand:
    - **What happened** in the video
    - **Who** was involved (actors)
    - **What objects** were present
    - **When** events occurred (timeline)
    - **Why** things happened (cause & effect)
    
    ### How it Works
    
    1. **Frame Extraction**: Samples frames from your video at regular intervals
    2. **Vision Analysis**: Uses AI vision models to understand each frame
    3. **Temporal Reasoning**: Connects frames to build a timeline
    4. **Intelligence Synthesis**: Creates a comprehensive analysis with actors, objects, and causality
    
    ### Technology Stack
    
    - **Frontend**: Streamlit
    - **Video Processing**: OpenCV + MoviePy
    - **AI Model**: Vision-Language Models via OpenRouter
    - **Current Model**: NVIDIA Nemotron VL / Gemini 2.0 Flash
    
    ### Features
    
    - ✅ Upload videos in multiple formats (MP4, MOV, AVI, MKV)
    - ✅ Automatic frame sampling and analysis
    - ✅ Timeline generation with timestamps
    - ✅ Actor and object detection
    - ✅ Cause-effect relationship mapping
    - ✅ Multi-page dashboard for deep analysis
    
    ### Privacy
    
    - Videos are processed locally and temporarily
    - Only compressed frames are sent to AI models
    - No permanent storage of your videos
    
    ---
    
    **Built with ❤️ using open-source AI models**
    """)
    
    with st.expander("📊 Model Configuration"):
        st.code("""
Model: nvidia/nemotron-nano-12b-v2-vl:free
API: OpenRouter
Frame Sampling: 0.5 FPS
Max Frames: 10
Image Resolution: 512px
Compression: 70% JPEG
        """, language="yaml")
