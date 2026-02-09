import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card";

export default function Timeline({ segments }) {
  const totalDuration = segments.length ? segments[segments.length - 1].end : 0;

  return (
    <Card className="space-y-4 border border-border/60 bg-card/90 p-6 shadow-base">
      <CardHeader className="p-0">
        <div className="flex items-center justify-between gap-4">
          <CardTitle className="text-2xl font-semibold">Segment overview</CardTitle>
          <p className="text-xs uppercase tracking-[0.4em] text-muted-foreground/70">
            Real-time
          </p>
        </div>
        <CardDescription className="text-sm text-muted-foreground/80">
          {segments.length} segments · {totalDuration.toFixed(2)}s total
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6 p-0 pt-4">
        {segments.map((segment, index) => {
          const percent = totalDuration
            ? ((segment.end - segment.start) / totalDuration) * 100
            : 0;
          return (
            <article className="space-y-2" key={`${segment.label}-${index}`}>
              <div className="flex items-center justify-between text-sm text-muted-foreground/70">
                <p className="text-base font-semibold text-foreground">{segment.label}</p>
                <span className="text-xs tracking-wide text-muted-foreground/60">
                  {segment.start.toFixed(2)}s – {segment.end.toFixed(2)}s
                </span>
              </div>
              <div className="h-2 w-full overflow-hidden rounded-full bg-muted/40">
                <span
                  className="block h-full rounded-full bg-gradient-to-r from-primary to-accent transition-[width] duration-200"
                  style={{ width: `${percent}%` }}
                />
              </div>
            </article>
          );
        })}
      </CardContent>
    </Card>
  );
}