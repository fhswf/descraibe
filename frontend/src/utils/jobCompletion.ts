import type { JobData } from '../types';

function hasGptRecords(data: JobData): boolean {
    return [data.gpt_records, data.gpt_records_broadcast, data.gpt_records_directors]
        .some(value => Array.isArray(value) ? value.length > 0 : Boolean(value));
}

function hasFinalMp4(data: JobData): boolean {
    // The API returns final_mp4_path as null when a newer generation run
    // invalidated the previous export, so trust it when present.
    if ('final_mp4_path' in data) return Boolean(data.final_mp4_path);
    const outputPaths = data.output_paths as Record<string, unknown> | undefined;
    return Boolean(outputPaths?.final_mp4);
}

export function computeDoneSteps(data: JobData): Set<number> {
    const done = new Set<number>();
    if (data.video_stats) done.add(0);
    if ((data.pauses_count ?? 0) > 0) done.add(1);
    if (data.transcript_meta) done.add(2);
    if ((data.slots_count ?? 0) > 0) done.add(3);
    if ((data.images_count ?? 0) > 0) done.add(4);
    if (data.person_stages?.tracking_ready) done.add(5);
    if (data.person_stages?.identities_ready && !data.person_stages.identities_stale) done.add(6);
    if (data.attribute_stage?.ready && !data.attribute_stage.stale) done.add(7);
    if (hasGptRecords(data)) done.add(8);
    if (hasFinalMp4(data)) done.add(9);
    return done;
}
