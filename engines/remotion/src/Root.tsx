import React from "react";
import { Composition } from "remotion";
import { ViralShort } from "./ViralShort";
import { ViralShortProps } from "./types";

const defaultProps: ViralShortProps = {
  mediaFile: "sample.mp4",
  hookLine: "WAIT FOR THE TWIST...",
  handle: "@ViralASAP",
  durationInSec: 30,
  captions: [],
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="ViralShort"
      component={ViralShort}
      fps={30}
      width={1080}
      height={1920}
      durationInFrames={900}
      defaultProps={defaultProps}
      calculateMetadata={({ props }) => ({
        durationInFrames: Math.max(30, Math.round((props.durationInSec || 30) * 30)),
      })}
    />
  );
};
