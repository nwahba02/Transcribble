//
//  LoginPage.swift
//  petography
//
//  Created by Arpi Mangasaryan on 9/12/24.
//
import SwiftUI

struct LoginView: View{
    @State private var username = ""
    @State private var password = ""
    
    var body: some View{
        NavigationView{
            VStack(alignment: .leading){
                Text("Log in")
                    .font(.largeTitle)
                    .fontWeight(.bold)
                    .padding(.horizontal,140)
                    .padding(.top, 15)
                Image("logo")
                    .resizable()
                    .scaledToFit()
                    .frame(width: 150, height: 150)
                    .padding(.vertical, 20)
                    .padding(.horizontal, 120)
                VStack(spacing: 24){
                    InputView(text: $username, title: "Username", placeholder: "username")
                        .autocapitalization(.none)
                    InputView(text: $password, title: "Password", placeholder: "Enter your password", isValid: true)
                }
                .padding(.horizontal)
                .padding(.top, 12)
                
                Button(action: {
                    // Action for login
                }) {
                    Text("Login")
                        .fontWeight(.semibold)
                        .font(.headline)
                        .foregroundColor(.white)
                        .padding()
                        .frame(maxWidth: .infinity)
                        .background(Color.pink)
                        .cornerRadius(12)
                }
                
                .padding(.top, 20)
                .padding(.horizontal, 20)
                Spacer()
                
                NavigationLink(destination: SignUpView()){
                    HStack(spacing: 3){
                        Text("Don't have account?")
                        Text("Sign up")
                            .fontWeight(.bold)
                    }
                    .font(.system(size: 14))
                    .padding(.horizontal, 100)
                }
            }
            //.background(Color.pink.opacity(0.1).edgesIgnoringSafeArea(.all))
        }
    }
}

struct LoginView_Previews: PreviewProvider {
    static var previews: some View {
        LoginView()
    }
}

