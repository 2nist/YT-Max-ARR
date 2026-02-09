import Timeline from "../components/Timeline";

const sampleSegments = [
  { start: 0.0, end: 1.408, label: "N" },
  { start: 1.408, end: 12.5, label: "E:7" },
  { start: 12.5, end: 16.0, label: "F#:7" },
  { start: 16.0, end: 18.5, label: "A:maj" },
  { start: 18.5, end: 21.0, label: "G:maj" },
  { start: 21.0, end: 24.2, label: "E:min7" },
];

export default {
  title: "Components/Timeline",
  component: Timeline,
};

export const Example = {
  args: {
    segments: sampleSegments,
  },
};