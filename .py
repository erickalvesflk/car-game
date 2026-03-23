class Solution(object):
    def isPalindrome(self, x):
        
        x_str = str(x)
        x_inverted_str = ''.join([x_str[len(x_str) -1 - letter_i] for letter_i in range(len(x_str))])
        
        return x_str == x_inverted_str