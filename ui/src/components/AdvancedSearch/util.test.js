import { composeQueryText, parseQueryText } from './util';

describe('parseQueryText', () => {
  it('keeps a field range query as a single term', () => {
    const parsed = parseQueryText(
      'properties.date:[2020-01-01 TO 2020-01-05] AND Berlin'
    );
    expect(parsed.all).toEqual([
      'properties.date:[2020-01-01 TO 2020-01-05]',
      'AND',
      'Berlin',
    ]);
  });

  it('keeps an exclusive range as a single term', () => {
    const parsed = parseQueryText('amount:{10 TO 20} Berlin');
    expect(parsed.all).toEqual(['amount:{10 TO 20}', 'Berlin']);
  });

  it('still splits plain words on whitespace', () => {
    expect(parseQueryText('foo bar').all).toEqual(['foo', 'bar']);
  });

  it('round-trips a range query', () => {
    const text = 'properties.date:[2020-01-01 TO 2020-01-05] Berlin';
    expect(composeQueryText(parseQueryText(text))).toBe(text);
  });
});
