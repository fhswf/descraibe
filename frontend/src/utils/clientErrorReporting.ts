type ClientErrorKind = 'uncaught_error' | 'unhandled_rejection' | 'react_error';

interface ClientErrorReport {
    kind: ClientErrorKind;
    message: string;
    stack?: string;
    source?: string;
    line?: number;
    column?: number;
    page?: string;
    componentStack?: string;
}

const MAX_REPORTS_PER_MINUTE = 10;
const REPORT_WINDOW_MS = 60_000;
const DUPLICATE_WINDOW_MS = 30_000;
let installed = false;
let reportTimes: number[] = [];
const recentReports = new Map<string, number>();

function errorMessage(error: unknown): string {
    if (error instanceof Error) return error.message || error.name;
    if (typeof error === 'string') return error;
    try {
        return JSON.stringify(error) || String(error);
    } catch {
        return String(error);
    }
}

function errorStack(error: unknown): string | undefined {
    return error instanceof Error ? error.stack : undefined;
}

function reportClientError(report: ClientErrorReport): void {
    const now = Date.now();
    reportTimes = reportTimes.filter(timestamp => now - timestamp < REPORT_WINDOW_MS);
    const signature = `${report.kind}:${report.message}:${report.stack ?? ''}`;
    const previousReportAt = recentReports.get(signature);
    if (reportTimes.length >= MAX_REPORTS_PER_MINUTE
        || (previousReportAt !== undefined && now - previousReportAt < DUPLICATE_WINDOW_MS)) return;

    reportTimes.push(now);
    recentReports.set(signature, now);
    if (recentReports.size > 100) {
        for (const [key, timestamp] of recentReports) {
            if (now - timestamp >= DUPLICATE_WINDOW_MS) recentReports.delete(key);
        }
    }

    const { componentStack, ...reportFields } = report;
    void fetch('/api/client-errors', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        keepalive: true,
        body: JSON.stringify({
            ...reportFields,
            message: report.message.slice(0, 2000),
            stack: report.stack?.slice(0, 8000),
            source: report.source?.slice(0, 512),
            page: report.page?.slice(0, 512),
            component_stack: componentStack?.slice(0, 4000)
        })
    }).catch(() => undefined);
}

export function reportReactError(error: Error, componentStack: string | null | undefined): void {
    reportClientError({
        kind: 'react_error',
        message: errorMessage(error),
        stack: errorStack(error),
        page: window.location.pathname,
        componentStack: componentStack ?? undefined
    });
}

export function installClientErrorReporting(): void {
    if (installed || typeof window === 'undefined') return;
    installed = true;

    window.addEventListener('error', event => {
        const error = event.error as unknown;
        reportClientError({
            kind: 'uncaught_error',
            message: error ? errorMessage(error) : event.message || 'Uncaught browser error',
            stack: errorStack(error),
            source: event.filename || undefined,
            line: event.lineno || undefined,
            column: event.colno || undefined,
            page: window.location.pathname
        });
    });

    window.addEventListener('unhandledrejection', event => {
        reportClientError({
            kind: 'unhandled_rejection',
            message: errorMessage(event.reason),
            stack: errorStack(event.reason),
            page: window.location.pathname
        });
    });
}
