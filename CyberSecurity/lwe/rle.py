# complexity O(n)
def rle(st):
    n = len(st)
    i = 0

    encoded_string = ""

    while (i < n-1):
        count = 1
        while(i<n-1 and st[i] == st[i+1]):
            count+=1
            i+=1
        i+=1
        encoded_string += str(count) + st[i-1]
    
    return encoded_string


# if __name__ == "__main__":

#     st = "wwwwaaadexxxxxxywww"
#     encoded = rle(st)
#     print(len(encoded))
#     print(len(st))

