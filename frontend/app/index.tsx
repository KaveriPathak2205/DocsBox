import { View } from 'react-native';
import { useTheme } from '@/src/theme/ThemeProvider';

// Placeholder — the real routing decision happens in _layout.tsx once auth loads.
export default function Index() {
  const { theme } = useTheme();
  return <View style={{ flex: 1, backgroundColor: theme.bg }} />;
}
