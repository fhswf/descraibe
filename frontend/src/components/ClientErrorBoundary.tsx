import React, { Component, type ErrorInfo, type ReactNode } from 'react';
import { reportReactError } from '../utils/clientErrorReporting';

interface ClientErrorBoundaryProps {
    children: ReactNode;
}

interface ClientErrorBoundaryState {
    hasError: boolean;
}

export class ClientErrorBoundary extends Component<ClientErrorBoundaryProps, ClientErrorBoundaryState> {
    state: ClientErrorBoundaryState = { hasError: false };

    static getDerivedStateFromError(): ClientErrorBoundaryState {
        return { hasError: true };
    }

    componentDidCatch(error: Error, info: ErrorInfo): void {
        reportReactError(error, info.componentStack);
    }

    render(): ReactNode {
        if (this.state.hasError) {
            return <div role="alert" className="m-8 rounded-lg border border-red-500 p-6 text-text-primary">
                <h1 className="text-lg font-semibold">Ein unerwarteter Fehler ist aufgetreten.</h1>
                <p className="mt-2 text-sm text-text-secondary">Bitte laden Sie die Seite neu.</p>
                <button type="button" className="mt-4 rounded-md bg-violet-600 px-4 py-2 text-white" onClick={() => window.location.reload()}>
                    Neu laden
                </button>
            </div>;
        }
        return this.props.children;
    }
}
