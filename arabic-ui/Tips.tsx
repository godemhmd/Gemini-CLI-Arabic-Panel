/**
 * @license
 * Copyright 2026 Google LLC
 * SPDX-License-Identifier: Apache-2.0
 */

import type React from 'react';
import { Box, Text } from 'ink';
import { theme } from '../semantic-colors.js';
import { type Config } from '@google/gemini-cli-core';

interface TipsProps {
  config: Config;
}

export const Tips: React.FC<TipsProps> = ({ config }) => {
  const geminiMdFileCount = config.getGeminiMdFileCount();

  return (
    <Box flexDirection="column" marginTop={1}>
      <Text color={theme.text.primary}>نصائح للبدء:</Text>
      {geminiMdFileCount === 0 && (
        <Text color={theme.text.primary}>
          1. أنشئ ملفات <Text bold>GEMINI.md</Text> لتخصيص تفاعلاتك
        </Text>
      )}
      <Text color={theme.text.primary}>
        {geminiMdFileCount === 0 ? '2.' : '1.'}{' '}
        <Text color={theme.text.secondary}>/help</Text> للمزيد من المعلومات
      </Text>
      <Text color={theme.text.primary}>
        {geminiMdFileCount === 0 ? '3.' : '2.'} اطرح أسئلة برمجية، أو عدّل الكود، أو شغّل الأوامر
      </Text>
      <Text color={theme.text.primary}>
        {geminiMdFileCount === 0 ? '4.' : '3.'} كن محددًا للحصول على أفضل النتائج
      </Text>
    </Box>
  );
};
