import { describe, expect, it } from 'vitest';
import { parseRawAmount, toDisplayAmount } from '../../src/index.js';

describe('public utility exports', () => {
    it('exports the amount helpers from the package root', () => {
        expect(typeof parseRawAmount).toBe('function');
        expect(typeof toDisplayAmount).toBe('function');
    });
});

describe('rln enum exports', () => {
    it('exports the AssetFilter discriminators as runtime values', async () => {
        const rln = await import('../../src/index.js');
        const filter: import('../../src/index.js').AssetFilter = {
            type: rln.AssetFilterIdType.Id,
            value: 'rgb:asset',
        };

        expect(filter.type).toBe('Id');
        expect(rln.AssetFilterAnyOrNoneType.AnyOrNone).toBe('AnyOrNone');
        expect(rln.AssetFilterNoneType.None).toBe('None');
    });
});
