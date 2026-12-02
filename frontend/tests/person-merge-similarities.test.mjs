import { test } from 'node:test';
import { chromium, expect } from '@playwright/test';
import { createServer } from 'vite';

test('the open person manager keeps cosine distances after a merge refresh', async () => {
    const fixture = `
        import React from 'react';
        import { createRoot } from 'react-dom/client';
        import { Context } from '/src/hooks/useJob.tsx';
        import { StepPersons } from '/src/components/features/StepPersons.tsx';
        function Fixture() {
            const [revision, setRevision] = React.useState(1);
            const value = {
                currentStep: 6,
                jobData: { job_id: 'fixture', status: 'idle', persons_version: '1:' + revision,
                    persons_count: revision === 1 ? 3 : 2,
                    person_stages: { identities_ready: true, tracking_ready: true } },
                progressData: {},
                fetchJobData: async () => setRevision(2),
                handleRunPersons: () => {},
            };
            return React.createElement(Context.Provider, { value }, React.createElement(StepPersons));
        }
        createRoot(document.getElementById('root')).render(React.createElement(Fixture));
    `;
    const server = await createServer({
        server: { host: '127.0.0.1', port: 0, open: false },
        plugins: [{
            name: 'person-merge-similarity-fixture',
            resolveId(id) { if (id === '/person-merge-fixture.js') return '\0person-merge-fixture'; },
            load(id) {
                if (id.replaceAll('\\', '/').endsWith('/src/hooks/useJob.tsx')) return `
                    import React from 'react';
                    export const Context = React.createContext(null);
                    export const useJob = () => React.useContext(Context);
                `;
                if (id === '\0person-merge-fixture') return fixture;
            },
            configureServer(vite) {
                vite.middlewares.use('/person-merge-test', async (_request, response, next) => {
                    try {
                        const html = await vite.transformIndexHtml('/person-merge-test',
                            '<div id="root"></div><script type="module" src="/person-merge-fixture.js"></script>');
                        response.setHeader('Content-Type', 'text/html');
                        response.end(html);
                    } catch (error) { next(error); }
                });
            },
        }],
    });
    let browser;
    try {
        await server.listen();
        browser = await chromium.launch({ channel: 'msedge', headless: true });
        const page = await browser.newPage();
        page.setDefaultTimeout(5000);
        page.on('pageerror', error => console.error('Browser error:', error.message));
        page.on('console', message => { if (message.type() === 'error') console.error('Browser console:', message.text()); });
        let revision = 1;
        let plainPersonReads = 0;
        const makePerson = id => ({
            person_id: id, name: `Person ${id}`, function: '', track_ids: [id],
            appearances: [{ start_s: id * 10, end_s: id * 10 + 1 }], appearances_count: id === 1 ? 1 : id === 2 ? 3 : 2,
            first_seen_ts: id * 10, last_seen_ts: id * 10 + 1, representative_crop_id: null,
        });
        const makeSnapshot = includeSimilarities => {
            const persons = revision === 1 ? [makePerson(1), makePerson(2), makePerson(3)]
                : revision === 2 ? [makePerson(2), makePerson(3)] : [makePerson(2)];
            const snapshot = {
                persons, tracks: [], unassigned_tracks: [], version: `1:${revision}`,
                analysis_id: 'fixture-analysis', revision, review_available: true,
            };
            if (includeSimilarities) {
                snapshot.person_similarities = revision === 1
                    ? [
                        { person_a: 1, person_b: 2, distance: 0.2, metric: 'cosine', suggested: false },
                        { person_a: 1, person_b: 3, distance: 0.3, metric: 'cosine', suggested: false },
                        { person_a: 2, person_b: 3, distance: 0.4, metric: 'cosine', suggested: false },
                    ]
                    : revision === 2
                        ? [{ person_a: 2, person_b: 3, distance: 0.1234, metric: 'cosine', suggested: true }]
                        : [];
            }
            return snapshot;
        };
        await page.route('**/api/jobs/fixture/**', async route => {
            const url = new URL(route.request().url());
            if (url.pathname.endsWith('/persons/merge')) {
                const body = route.request().postDataJSON();
                if (revision === 1) {
                    expect(body).toMatchObject({ source_person_id: 1, target_person_id: 2, version: '1:1' });
                    revision = 2;
                } else {
                    expect(body).toMatchObject({ source_person_id: 3, target_person_id: 2, version: '1:2' });
                    revision = 3;
                }
                return route.fulfill({ json: makeSnapshot(true) });
            }
            if (url.pathname.endsWith('/persons/2/tracks')) {
                return route.fulfill({ json: { version: `1:${revision}`, tracks: [] } });
            }
            if (url.pathname.endsWith('/persons')) {
                const includeSimilarities = url.searchParams.get('include_similarities') === 'true';
                if (!includeSimilarities) plainPersonReads++;
                return route.fulfill({ json: makeSnapshot(includeSimilarities) });
            }
            return route.fulfill({ status: 404, json: { error: 'Not found' } });
        });

        await page.goto(`${server.resolvedUrls.local[0]}person-merge-test`);
        await page.getByRole('button', { name: /Personen verwalten/ }).click();
        const dialog = page.getByRole('dialog', { name: 'Personen verwalten' });
        await expect(dialog).toBeVisible();
        await expect(dialog.locator('article').nth(0)).toContainText('Person 2');
        await expect(dialog.locator('article').nth(1)).toContainText('Person 3');
        await expect(dialog.locator('article').nth(2)).toContainText('Person 1');
        await page.getByRole('button', { name: 'Person 1 zum Zusammenführen auswählen' }).click();
        await dialog.locator('article').filter({ hasText: 'Person 2' })
            .getByRole('button', { name: 'Hier zusammenführen', exact: true }).click();
        await dialog.getByRole('button', { name: 'Zusammenführen bestätigen' }).click();

        await expect.poll(() => plainPersonReads).toBeGreaterThanOrEqual(2);
        await expect(dialog.getByText('0.1234', { exact: true }).first()).toBeVisible();

        await dialog.locator('article').nth(0).getByRole('button', { name: 'Details', exact: true }).click();
        const details = page.getByRole('dialog', { name: 'Tracks verwalten', exact: true });
        await expect(details.getByRole('region', { name: 'Ähnliche Kandidaten' })).toBeVisible();
        await details.getByRole('button', { name: 'In Person 2 zusammenführen', exact: true }).click();
        const mergeConfirmation = details.getByRole('alertdialog', { name: 'Zusammenführung bestätigen' });
        await expect(mergeConfirmation).toContainText('Person 3');
        await mergeConfirmation.getByRole('button', { name: 'Zusammenführen bestätigen', exact: true }).click();
        await expect(details.getByText('Person 3 wurde in Person 2 zusammengeführt.')).toBeVisible();
    } finally {
        await browser?.close();
        await server.close();
    }
});
