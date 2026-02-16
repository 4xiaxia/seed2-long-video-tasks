# Frontend Test Suite

This directory contains the complete test suite for the Next.js frontend application.

## Test Structure

```
__tests__/
├── lib/
│   ├── utils.test.ts       # Tests for utility functions
│   └── cn.test.ts          # Tests for className utility
├── stores/
│   ├── authStore.test.ts     # Tests for authentication Zustand store
│   └── timelineStore.test.ts # Tests for timeline Zustand store
└── components/
    └── button.test.tsx       # Tests for Button UI component
```

## Running Tests

```bash
# Install dependencies (if not already installed)
npm install

# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with coverage
npm test -- --coverage

# Run specific test file
npm test -- utils.test.ts
```

## Test Dependencies

The following packages are required (add to package.json if missing):

```json
{
  "devDependencies": {
    "@testing-library/react": "^14.1.2",
    "@testing-library/jest-dom": "^6.1.5",
    "@testing-library/user-event": "^14.5.1",
    "jest": "^29.7.0",
    "jest-environment-jsdom": "^29.7.0",
    "@types/jest": "^29.5.11"
  }
}
```

## Test Coverage

### lib/utils.test.ts (60+ tests)
- formatTime: Time formatting with hours, minutes, seconds, and milliseconds
- formatFileSize: File size formatting (Bytes, KB, MB, GB)
- formatDuration: Duration formatting with hours, minutes, seconds
- formatDate: Date formatting with Intl.DateTimeFormat
- formatRelativeTime: Relative time formatting (e.g., "2 hours ago")
- clamp: Value clamping between min and max
- range: Array generation with custom step
- validateEmail: Email validation with regex
- validatePassword: Password validation with strength requirements
- truncate: String truncation with ellipsis
- pluralize: Singular/plural word forms
- parseVideoDimensions: Video aspect ratio to dimensions
- getVideoAspectRatio: Calculate aspect ratio from dimensions

### lib/cn.test.ts (10 tests)
- Class name combination
- Conditional classes
- Tailwind class merging
- Array and object notation
- Null/undefined handling
- Class deduplication
- Hover/focus variants

### stores/authStore.test.ts (14 tests)
- Initial state verification
- User state management (setUser)
- Loading and error states
- Login success and failure
- Register success and failure
- Logout with state clearing
- Authentication check (checkAuth)
- Error handling

### stores/timelineStore.test.ts (18 tests)
- Initial state verification
- Timeline management (setTimeline)
- Playhead position updates
- Playing state management
- Zoom level updates
- Selected clip/track management
- Track operations (add, update, remove)
- Clip operations (add, update, remove, move)
- Multi-clip handling
- Store reset

### components/button.test.tsx (17 tests)
- Render with children
- Click event handling
- Disabled state behavior
- Variant classnames (default, destructive, outline, secondary, ghost, link)
- Size classnames (default, sm, lg, icon)
- Custom className merging
- Ref forwarding
- Base classes verification

## Writing New Tests

### Test File Naming
- Place test files in the same directory structure as source files
- Name test files with `.test.ts` or `.test.tsx` suffix
- Example: `src/components/ui/button.tsx` → `src/__tests__/components/button.test.tsx`

### Test Structure
```typescript
describe('ComponentOrFunction', () => {
  beforeEach(() => {
    // Setup before each test
  });

  it('should describe what it tests', () => {
    // Arrange
    // Act
    // Assert
  });
});
```

### Testing React Components
```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { Component } from '@/components/Component';

describe('Component', () => {
  it('should render correctly', () => {
    render(<Component />);
    expect(screen.getByText('Expected Text')).toBeInTheDocument();
  });
});
```

### Testing Zustand Stores
```typescript
import { renderHook, act } from '@testing-library/react';
import { useStore } from '@/stores/store';

describe('store', () => {
  beforeEach(() => {
    const { result } = renderHook(() => useStore());
    act(() => {
      result.current.reset();
    });
  });

  it('should update state', () => {
    const { result } = renderHook(() => useStore());
    act(() => {
      result.current.updateValue('new value');
    });
    expect(result.current.value).toBe('new value');
  });
});
```

## Mocking

### Mocking Modules
```typescript
jest.mock('@/lib/api', () => ({
  api: {
    login: jest.fn(),
    logout: jest.fn(),
  },
}));
```

### Mocking Module Functions
```typescript
import { someFunction } from '@/lib/module';

jest.mock('@/lib/module');

beforeEach(() => {
  (someFunction as jest.Mock).mockReturnValue('mocked value');
});
```

## Best Practices

1. **Test Behavior, Not Implementation**: Test what the component/function does, not how it does it
2. **Use Descriptive Test Names**: Test names should clearly describe what is being tested
3. **Arrange-Act-Assert**: Structure tests with setup, action, and verification
4. **One Assertion Per Test**: Keep tests focused on a single behavior
5. **Mock External Dependencies**: Isolate the code under test
6. **Clean Up After Tests**: Reset state and clear mocks in beforeEach/afterEach
7. **Test Edge Cases**: Include tests for error conditions, empty states, and boundary values

## CI/CD Integration

Add to your CI/CD pipeline:

```yaml
- name: Run Tests
  run: npm test -- --ci --coverage --maxWorkers=2

- name: Upload Coverage
  uses: codecov/codecov-action@v3
  with:
    files: ./coverage/lcov.info
```

## Troubleshooting

### Common Issues

1. **Module Resolution Errors**: Ensure path aliases in `jest.config.ts` match `tsconfig.json`
2. **DOM Not Available**: Verify `testEnvironment: 'jsdom'` in jest.config.ts
3. **Async Tests Timing Out**: Increase timeout or check for unresolved promises
4. **Mock Not Working**: Ensure mock is defined before imports

### Debug Tests

```bash
# Run with verbose output
npm test -- --verbose

# Debug specific test
node --inspect-brk node_modules/.bin/jest --runInBand utils.test.ts
```
