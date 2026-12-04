import React from "react";
import { AbsoluteFill, Audio, Composition, registerRoot, staticFile } from "remotion";
import { LiftScene, LIFT_FRAMES } from "./scenes/LiftScene";

// Put your narration in public/ and give its name in a props file: { "voice": "voice.mp3" }
const Short: React.FC<{ voice: string }> = ({ voice }) => (
  <AbsoluteFill>
    <LiftScene />
    {voice ? <Audio src={staticFile(voice)} /> : null}
  </AbsoluteFill>
);
const Root: React.FC = () => (
  <Composition id="Short" component={Short} defaultProps={{ voice: "" }} durationInFrames={LIFT_FRAMES} fps={30} width={1080} height={1920} />
);
registerRoot(Root);
