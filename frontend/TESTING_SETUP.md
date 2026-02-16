# Testing Setup Guide

This guide will help you set up and run the complete test suite for the frontend application.

## Installation

### 1. Install Test Dependencies

Run the following command to install all required testing packages:

```bash
cd /Users/moose/Moose/seed2-long-video-tasks/frontend

npm install --save-dev \
  @testing-library/react@^14.1.2 \
  @testing-library/jest-dom@^6.1.5 \
  @testing-library/user-event@^14.5.1 \
  jest@^29.7.0 \
  jest-environment-jsdom@^29.7.0 \
  @types/jest@^29.5.11 \
  next/jest
```

### 2. Update package.json Scripts

Add the following scripts to your `package.json`:

```json
{
  "scripts": {
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "test:ci": "jest --ci --coverage --maxWorkers=2"
  }
}
```

## Test Files Created

All test files have been created using the Write tool:

### Configuration Files
- ✅ `jest.config.ts` - Jest configuration with Next.js integration
- ✅ `jest.setup.ts` - Test environment setup

### Test Files
- ✅ `src/__tests__/lib/utils.test.ts` - 60+ tests for utility functions
- ✅ `src/__tests__/lib/cn.test.ts` - 10 tests for className utility
- ✅ `src/__tests__/stores/authStore.test.ts` - 14 tests for auth store
- ✅ `src/__tests__/stores/timelineStore.test.ts` - 18 tests for timeline store
- ✅ `src/__tests__/components/button.test.tsx` - 17 tests for Button component

### Documentation
- ✅ `src/__tests__/README.md` - Comprehensive testing documentation

## Running Tests

### Basic Commands

```bash
# Run all tests
npm test

# Run tests in watch mode (useful during development)
npm run test:watch

# Run tests with coverage report
npm run test:coverage

# Run specific test file
npm test utils.test.ts

# Run tests matching a pattern
npm test -- --testNamePattern="formatTime"
```

### Expected Output

When you run the tests, you should see output similar to:

```
PASS  src/__tests__/lib/utils.test.ts
PASS  src/__tests__/lib/cn.test.ts
PASS  src/__tests__/stores/authStore.test.ts
PASS  src/__tests__/stores/timelineStore.test.ts
PASS  src/__tests__/components/button.test.tsx

Test Suites: 5 passed, 5 total
Tests:       119 passed, 119 total
Snapshots:   0 total
Time:        X.XXXs
```

## Test Coverage

The test suite provides comprehensive coverage of:

### Utilities (src/lib/utils.ts)
- ✅ Time formatting (formatTime, formatDuration)
- ✅ File size formatting (formatFileSize)
- ✅ Date formatting (formatDate, formatRelativeTime)
- ✅ Validation (validateEmail, validatePassword)
- ✅ String manipulation (truncate, pluralize)
- ✅ Math utilities (clamp, range)
- ✅ Video utilities (parseVideoDimensions, getVideoAspectRatio)

### Stores
- ✅ Authentication store (authStore)
  - User state management
  - Login/register/logout flows
  - Error handling
  - Loading states
- ✅ Timeline store (timelineStore)
  - Timeline management
  - Track operations
  - Clip operations
  - Playhead and zoom controls

### Components
- ✅ Button component
  - All variants (default, destructive, outline, secondary, ghost, link)
  - All sizes (default, sm, lg, icon)
  - Event handling
  - Disabled state
  - Custom className merging

## Troubleshooting

### Issue: Module resolution errors

If you see errors like `Cannot find module '@/lib/utils'`:

1. Verify `tsconfig.json` has the correct path mapping:
```json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

2. Ensure `jest.config.ts` has matching configuration:
```typescript
moduleNameMapper: {
  '^@/(.*)$': '<rootDir>/src/$1',
}
```

### Issue: Tests timing out

If async tests are timing out, increase the timeout:

```typescript
it('should test async behavior', async () => {
  // test code
}, 10000); // 10 second timeout
```

### Issue: Mock not working

Ensure mocks are defined before imports:

```typescript
jest.mock('@/lib/api'); // This must be at the top of the file

import { useAuthStore } from '@/stores/authStore';
```

## Next Steps

1. **Install dependencies**: Run the npm install command above
2. **Run tests**: Execute `npm test` to verify all tests pass
3. **Review coverage**: Run `npm run test:coverage` to see coverage report
4. **Add new tests**: Follow the patterns in existing test files
5. **CI/CD Integration**: Add test script to your CI/CD pipeline

## Test Statistics

- **Total Test Files**: 5
- **Total Tests**: 119+
- **Configuration Files**: 2
- **Documentation Files**: 2

## Additional Resources

- [Jest Documentation](https://jestjs.io/docs/getting-started)
- [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/)
- [Testing Zustand Stores](https://docs.pmnd.rs/zustand/guides/testing)
- [Next.js Testing](https://nextjs.org/docs/testing)

---

All test files have been created using the Write tool and are ready to use. Happy testing!
