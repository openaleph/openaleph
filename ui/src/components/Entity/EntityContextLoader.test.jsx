import { EntityContextLoader } from './EntityContextLoader';

jest.mock('app/withRouter', () => (Component) => Component);
jest.mock('actions', () => ({}));
jest.mock('selectors', () => ({}));
jest.mock('queries', () => ({}));

describe.each(['mount', 'schema update'])(
  'Screening prefetch on %s',
  (phase) => {
    it.each([
      ['Table', false, true, false],
      ['PlainText', false, true, true],
      ['Audio', false, true, true],
      ['PlainText', true, true, false],
      ['PlainText', false, false, false],
    ])(
      'handles %s (preview=%s, query should load=%s)',
      (schemaName, isPreview, shouldLoad, shouldPrefetch) => {
        const queryPercolate = jest.fn();
        const percolateQuery = { path: 'entities/example/percolate' };
        const entity = {
          schema: {
            isDocument: () => true,
            isA: (name) => name === schemaName,
          },
        };
        const loader = new EntityContextLoader({
          entity: phase === 'mount' ? entity : {},
          isPreview,
          tagsResult: {},
          expandResult: {},
          moreLikeThisResult: {},
          childrenResult: {},
          percolateResult: { shouldLoad },
          percolateQuery,
          queryPercolate,
        });

        loader.componentDidMount();
        if (phase === 'schema update') {
          expect(queryPercolate).not.toHaveBeenCalled();
          loader.props = { ...loader.props, entity };
          loader.componentDidUpdate();
        }

        if (shouldPrefetch) {
          expect(queryPercolate).toHaveBeenCalledTimes(1);
          expect(queryPercolate).toHaveBeenCalledWith({
            query: percolateQuery,
          });
        } else {
          expect(queryPercolate).not.toHaveBeenCalled();
        }
      }
    );
  }
);
