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

interface RegisterProps {
  onSwitchToLogin: () => void;
}

export default function Register({ onSwitchToLogin }: RegisterProps) {
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { register } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Validation
    if (password !== confirmPassword) {
      alert('Passwords do not match');
      return;
    }

    if (password.length < 8) {
      alert('Password must be at least 8 characters long');
      return;
    }

    if (username.length < 3) {
      alert('Username must be at least 3 characters long');
      return;
    }

    setIsLoading(true);

    try {
      await register(email, username, password);
      // Successfully registered
    } catch (error) {
      alert(error instanceof Error ? error.message : 'Registration failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box maxW="400px" mx="auto" mt={8} p={6} borderWidth={1} borderRadius="lg" boxShadow="lg" bg="white">
      <VStack gap={4} as="form" onSubmit={handleSubmit} width="100%">
        <Heading size="lg" color="black">Register</Heading>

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
          <Text fontWeight="medium" color="black">Username *</Text>
          <Input
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Choose a username"
            maxLength={50}
            required
            color="black"
            bg="white"
            borderColor="gray.300"
          />
          <Text fontSize="sm" color="gray.600">3-50 characters</Text>
        </Stack>

        <Stack gap={2} width="100%">
          <Text fontWeight="medium" color="black">Password *</Text>
          <Input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Create a password"
            maxLength={72}
            required
            color="black"
            bg="white"
            borderColor="gray.300"
          />
          <Text fontSize="sm" color="gray.600">8-72 characters</Text>
        </Stack>

        <Stack gap={2} width="100%">
          <Text fontWeight="medium" color="black">Confirm Password *</Text>
          <Input
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder="Confirm your password"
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
          {isLoading ? 'Creating account...' : 'Register'}
        </Button>

        <Text color="black">
          Already have an account?{' '}
          <Link color="blue.500" onClick={onSwitchToLogin} cursor="pointer">
            Login here
          </Link>
        </Text>
      </VStack>
    </Box>
  );
}
