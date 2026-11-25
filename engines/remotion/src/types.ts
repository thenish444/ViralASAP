export interface CaptionSegment {
  start: number;
  end: number;
  text: string;
}

export interface ViralShortProps {
  mediaFile: string;
  hookLine: string;
  handle: string;
  durationInSec: number;
  captions: CaptionSegment[];
}
