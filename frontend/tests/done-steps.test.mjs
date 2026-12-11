// Run from frontend: node --test tests/done-steps.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { computeDoneSteps } from '../src/utils/jobCompletion.ts';

const baseJob = {
    job_id: 'fixture',
    status: 'idle',
    video_stats: {},
    pauses_count: 1,
    transcript_meta: {},
    slots_count: 1,
    images_count: 1,
    person_stages: { tracking_ready: true, identities_ready: true, identities_stale: false },
    attribute_stage: { ready: true, stale: false },
};

test('generation and TTS completion survive a job refresh', () => {
    const done = computeDoneSteps({
        ...baseJob,
        gpt_records: [{ id: 'r1', slot_id: 1, text: 'a', ad: true }],
        final_mp4_path: '/tmp/jobs/fixture/output_broadcast.mp4',
        output_paths: { final_mp4: 'output_broadcast.mp4', srt: 'output_broadcast.srt' },
    });
    assert.ok(done.has(8), 'Generate step (index 8) must be marked done');
    assert.ok(done.has(9), 'TTS step (index 9) must be marked done');
});

test('generate is not done without records and TTS is not done without the final MP4', () => {
    const done = computeDoneSteps({
        ...baseJob,
        gpt_records: [],
        final_mp4_path: null,
        output_paths: { srt: 'output_broadcast.srt' },
    });
    assert.equal(done.has(8), false);
    assert.equal(done.has(9), false);
});

test('an invalidated export does not stay done through a stale output path', () => {
    const done = computeDoneSteps({
        ...baseJob,
        final_mp4_path: null,
        output_paths: { final_mp4: 'output_broadcast.mp4' },
    });
    assert.equal(done.has(9), false);
});

test('explicit completion fields are honored when present', () => {
    const done = computeDoneSteps({
        ...baseJob,
        gpt_records_directors: [{ id: 'r1', slot_id: 1, text: 'a', ad: true }],
        final_mp4_path: '/tmp/output_directors.mp4',
    });
    assert.ok(done.has(8));
    assert.ok(done.has(9));
});

test('empty completion fields do not mark steps done', () => {
    const done = computeDoneSteps({
        ...baseJob,
        gpt_records: [],
        gpt_records_broadcast: [],
        gpt_records_directors: [],
        final_mp4_path: null,
        output_paths: {},
    });
    assert.equal(done.has(8), false);
    assert.equal(done.has(9), false);
});
