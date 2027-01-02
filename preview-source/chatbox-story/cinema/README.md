# ChatBox Pro — cinematic shop story (review only)
This is a fictional Blender-modeled store and rigged digital characters, not recorded people and not product screen footage.
- Original real source logo assets verified by SHA-256; source logo appears in header and CTA.
- MakeHuman MPFB 2.0.18, CC0 core character assets; inherited actor setup in ../chatbox-dialogue/actors.py.
- Narrative asset: concept/chatbox-story/spec.json; voice workflow run 53241705595, artifact 18442394381 (Microsoft hi-IN-MadhurNeural with distinct positive/negative pitch profiles, not separate voice models).
- Blender actual rendered camera views and skeletal walk, facial morph plates; Rhubarb phonetic cues, composited digital camera pushes, optical interpolation and OIDN clean plates. This is a limited-pose 3D animation preview, not a frame-by-frame high-budget film. Hindi phonetic mouth synchronization is approximate.
- Phone chat, team inbox, keyword rule and contacts are original conceptual visualizations, not a claim to display actual product UI. No production replacement, publication or other product pack change.
- Workflow only runs on the dedicated preview branch; no other marketing repo Actions used.
- Reproduce: put cinema_scene.py and run_cinema.sh alongside actors.py and its MPFB environment; place the other scripts in cinema/. Render scene then walk; prepare exact voice using timeline.py, generate eight Rhubarb cue JSON files, run denoise.py, interp.py, compose.py. OIDN v2.5.1 from https://github.com/RenderKit/oidn/releases/tag/v2.5.1.
