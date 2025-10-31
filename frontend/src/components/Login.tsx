import { useState } from 'react';
import {
  Box,
  Button,
  Input,
  VStack,
  Heading,
  Text,
  Link,
  Stack,
} from '@chakra-ui/react';
import { useAuth } from '../contexts/AuthContext';

interface LoginProps {
  onSwitchToRegister: () => void;
}

export default function Login({ onSwitchToRegister }: LoginProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      await login(email, password);
      // Successfully logged in
    } catch (error) {
      alert(error instanceof Error ? error.message : 'Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box maxW="400px" mx="auto" mt={8} p={6} borderWidth={1} borderRadius="lg" boxShadow="lg" bg="white">
      <VStack gap={4} as="form" onSubmit={handleSubmit} width="100%">
        <Heading size="lg" color="black">Login</Heading>

        <Stack gap={2} width="100%">
          <Text fontWeight="medium" color="black">Email *</Text>
          <Input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter your email"
            required
            color="black"
            bg="white"
            borderColor="gray.300"
          />
        </Stack>

        <Stack gap={2} width="100%">
          <Text fontWeight="medium" color="black">Password *</Text>
          <Input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
            maxLength={72}
            required
            color="black"
            bg="white"
            borderColor="gray.300"
          />
        </Stack>

        <Button
          type="submit"
          colorPalette="blue"
          width="100%"
          loading={isLoading}
        >
          {isLoading ? 'Logging in...' : 'Login'}
        </Button>

        <Text color="black">
          Don't have an account?{' '}
          <Link color="blue.500" onClick={onSwitchToRegister} cursor="pointer">
            Register here
          </Link>
        </Text>
      </VStack>
    </Box>
  );
}
